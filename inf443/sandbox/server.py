"""Code execution server that runs INSIDE the Docker sandbox container.

The host (our agents) talks to this server over HTTP. It mimics the parts of
E2B's interface that the book's agent uses:

    POST   /sessions                    -> create a session (fresh namespace)
    POST   /sessions/<id>/run_code      -> run Python code, keep variables
    POST   /sessions/<id>/commands      -> run a shell command
    POST   /sessions/<id>/files         -> write a file into the sandbox
    DELETE /sessions/<id>               -> end the session
    GET    /health                      -> liveness check

Design notes
- Stateful: each session keeps its own globals dict, so variables survive
  between run_code calls (like E2B's Jupyter kernel).
- Tools: Python files in /tools (mounted read-only from the host) are loaded
  into every new session, so dynamically created tools are callable by name.
- Charts: matplotlib figures left open after a run are saved as PNG files to
  /workspace/outputs/<session_id>/, which is mounted to the host.
- Timeouts: http.server handles requests in the main thread, so signal.alarm
  can interrupt runaway code.
"""

import ast
import base64
import contextlib
import io
import json
import os
import signal
import subprocess
import traceback
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display inside the container
import matplotlib.pyplot as plt  # noqa: E402

TOOLS_DIR = Path(os.environ.get("TOOLS_DIR", "/tools"))
WORK_DIR = Path(os.environ.get("WORK_DIR", "/workspace"))
OUTPUT_DIR = WORK_DIR / "outputs"
EXEC_TIMEOUT = int(os.environ.get("EXEC_TIMEOUT", "60"))
MAX_OUTPUT_CHARS = 20_000

SESSIONS: dict[str, dict] = {}


class ExecutionTimeout(Exception):
    pass


def _on_alarm(signum, frame):
    raise ExecutionTimeout(f"Execution exceeded {EXEC_TIMEOUT} seconds")


signal.signal(signal.SIGALRM, _on_alarm)


def _truncate(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    return text[:MAX_OUTPUT_CHARS] + f"\n... [truncated {len(text) - MAX_OUTPUT_CHARS} chars]"


def load_tools(namespace: dict) -> list[str]:
    """Execute every tools/*.py file in the session namespace."""
    loaded = []
    if not TOOLS_DIR.exists():
        return loaded
    for path in sorted(TOOLS_DIR.glob("*.py")):
        try:
            exec(compile(path.read_text(), str(path), "exec"), namespace)
            loaded.append(path.stem)
        except Exception as e:  # a broken tool must not break the session
            print(f"[sandbox] failed to load tool {path.name}: {e}", flush=True)
    return loaded


def new_session() -> tuple[str, list[str]]:
    session_id = uuid.uuid4().hex[:12]
    namespace = {"__name__": "__main__"}
    tools = load_tools(namespace)
    SESSIONS[session_id] = {"ns": namespace, "chart_count": 0}
    (OUTPUT_DIR / session_id).mkdir(parents=True, exist_ok=True)
    return session_id, tools


def run_code(session: dict, session_id: str, code: str) -> dict:
    """Run code; if the last statement is an expression, return its value."""
    ns = session["ns"]
    stdout, stderr = io.StringIO(), io.StringIO()
    result_text, error = None, None

    try:
        tree = ast.parse(code)
        last_expr = None
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            last_expr = ast.Expression(tree.body.pop().value)

        signal.alarm(EXEC_TIMEOUT)
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            exec(compile(tree, "<code>", "exec"), ns)
            if last_expr is not None:
                value = eval(compile(last_expr, "<code>", "eval"), ns)
                if value is not None:
                    result_text = repr(value)
    except BaseException as e:  # includes ExecutionTimeout and SystemExit
        error = {
            "name": type(e).__name__,
            "value": str(e),
            "traceback": traceback.format_exc(limit=5),
        }
    finally:
        signal.alarm(0)

    # Save any open matplotlib figures
    charts = []
    for num in plt.get_fignums():
        session["chart_count"] += 1
        path = OUTPUT_DIR / session_id / f"chart_{session['chart_count']}.png"
        plt.figure(num).savefig(path, dpi=120, bbox_inches="tight")
        charts.append(str(path))
    plt.close("all")

    return {
        "stdout": _truncate(stdout.getvalue()),
        "stderr": _truncate(stderr.getvalue()),
        "results": [{"text": result_text}] if result_text is not None else [],
        "charts": charts,
        "error": error,
    }


def run_command(command: str, timeout: int) -> dict:
    try:
        proc = subprocess.run(
            command, shell=True, capture_output=True, text=True,
            cwd=WORK_DIR, timeout=timeout,
        )
        return {
            "stdout": _truncate(proc.stdout),
            "stderr": _truncate(proc.stderr),
            "exit_code": proc.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": f"Command timed out after {timeout}s", "exit_code": 124}


def write_file(path: str, content_b64: str) -> dict:
    target = Path(path)
    if not target.is_absolute():
        target = WORK_DIR / target
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(base64.b64decode(content_b64))  # binary-safe transfer
    return {"path": str(target)}


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, payload: dict):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length) or b"{}")

    def _session(self, parts):
        session_id = parts[1]
        session = SESSIONS.get(session_id)
        if session is None:
            self._send(404, {"error": f"unknown session {session_id}"})
        return session_id, session

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "sessions": len(SESSIONS)})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        parts = self.path.strip("/").split("/")
        if parts == ["sessions"]:
            session_id, tools = new_session()
            self._send(200, {"session_id": session_id, "tools": tools})
            return
        if len(parts) != 3 or parts[0] != "sessions":
            self._send(404, {"error": "not found"})
            return
        session_id, session = self._session(parts)
        if session is None:
            return
        body = self._body()
        action = parts[2]
        if action == "run_code":
            self._send(200, run_code(session, session_id, body.get("code", "")))
        elif action == "commands":
            self._send(200, run_command(body.get("command", ""), int(body.get("timeout", EXEC_TIMEOUT))))
        elif action == "files":
            self._send(200, write_file(body["path"], body["content_b64"]))
        else:
            self._send(404, {"error": f"unknown action {action}"})

    def do_DELETE(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 2 and parts[0] == "sessions":
            SESSIONS.pop(parts[1], None)
            self._send(200, {"deleted": parts[1]})
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):  # one short line per request
        print(f"[sandbox] {self.command} {self.path} -> {args[1] if len(args) > 1 else ''}", flush=True)


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    port = int(os.environ.get("PORT", "8000"))
    print(f"[sandbox] listening on :{port}, tools dir: {TOOLS_DIR}", flush=True)
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
