"""Two interchangeable sandboxes with ONE interface: local Docker and remote E2B.

Both backends offer the same four operations, so the agents never need to know
which one they are using:

    run_code(code)        -> dict(stdout, stderr, result, error, charts)
    run_command(command)  -> dict(stdout, stderr, exit_code)
    write_file(path, data)
    kill()

Both also behave the same way in the two things our project cares about:
- tools saved in tools_store/ are loaded into every new session;
- matplotlib figures are saved as PNG files under outputs/<session_id>/.
This keeps the E2B-vs-Docker comparison (task 6) fair.
"""

from __future__ import annotations

import ast
import base64
import time
from pathlib import Path

import httpx

BASE_DIR = Path(__file__).resolve().parent
TOOLS_DIR = BASE_DIR / "tools_store"
OUTPUTS_DIR = BASE_DIR / "outputs"
EXEC_TIMEOUT = 60  # seconds, same limit for both backends


class DockerSandbox:
    """Client for the sandbox service defined in docker-compose.yml."""

    kind = "docker"

    def __init__(self, url: str = "http://127.0.0.1:8000"):
        self.url = url
        self.http = httpx.Client(base_url=url, timeout=EXEC_TIMEOUT + 15)
        try:
            response = self.http.post("/sessions")
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise RuntimeError(
                "Docker sandbox is not reachable. Start it with:\n"
                "  docker compose -f inf443/docker-compose.yml up -d --build"
            ) from e
        data = response.json()
        self.session_id = data["session_id"]
        self.loaded_tools = data["tools"]

    def run_code(self, code: str) -> dict:
        data = self.http.post(f"/sessions/{self.session_id}/run_code", json={"code": code}).json()
        # The container saves charts under /workspace/outputs, which is
        # mounted from inf443/outputs on the host.
        charts = [str(OUTPUTS_DIR / Path(p).relative_to("/workspace/outputs")) for p in data["charts"]]
        return {
            "stdout": data["stdout"],
            "stderr": data["stderr"],
            "result": data["results"][0]["text"] if data["results"] else None,
            "error": data["error"],
            "charts": charts,
        }

    def run_command(self, command: str) -> dict:
        return self.http.post(
            f"/sessions/{self.session_id}/commands", json={"command": command}
        ).json()

    def write_file(self, path: str, data: bytes) -> str:
        payload = {"path": path, "content_b64": base64.b64encode(data).decode()}
        return self.http.post(f"/sessions/{self.session_id}/files", json=payload).json()["path"]

    def kill(self) -> None:
        try:
            self.http.delete(f"/sessions/{self.session_id}")
        finally:
            self.http.close()


# Runs after every E2B execution: saves open figures, like our Docker server does.
_E2B_SAVE_FIGURES = """
import matplotlib.pyplot as _plt, os as _os
_os.makedirs('/home/user/outputs', exist_ok=True)
_saved = []
for _n in _plt.get_fignums():
    _p = f'/home/user/outputs/fig_{_n}_{len(_os.listdir("/home/user/outputs"))}.png'
    _plt.figure(_n).savefig(_p, dpi=120, bbox_inches='tight')
    _saved.append(_p)
_plt.close('all')
_saved
"""


class E2BSandbox:
    """Wrapper around E2B's cloud sandbox with the same interface."""

    kind = "e2b"

    def __init__(self):
        from e2b_code_interpreter import Sandbox

        self.sandbox = Sandbox.create(timeout=600)
        self.session_id = f"e2b_{self.sandbox.sandbox_id[:12]}"
        self.chart_count = 0
        (OUTPUTS_DIR / self.session_id).mkdir(parents=True, exist_ok=True)
        # E2B cannot see our volume, so we upload the tools' source code
        self.loaded_tools = []
        for path in sorted(TOOLS_DIR.glob("*.py")):
            execution = self.sandbox.run_code(path.read_text())
            if execution.error is None:
                self.loaded_tools.append(path.stem)

    def _save_png(self, png_bytes: bytes) -> str:
        self.chart_count += 1
        path = OUTPUTS_DIR / self.session_id / f"chart_{self.chart_count}.png"
        path.write_bytes(png_bytes)
        return str(path)

    def run_code(self, code: str) -> dict:
        execution = self.sandbox.run_code(code, timeout=EXEC_TIMEOUT)
        charts, result_text = [], None
        for r in execution.results:
            if r.png:  # figures E2B displayed automatically
                charts.append(self._save_png(base64.b64decode(r.png)))
            elif r.is_main_result and r.text is not None:
                result_text = r.text
        # Figures that were created but not displayed
        saved = self.sandbox.run_code(_E2B_SAVE_FIGURES)
        if saved.error is None and saved.results and saved.results[0].text:
            for remote_path in ast.literal_eval(saved.results[0].text):
                charts.append(self._save_png(self.sandbox.files.read(remote_path, format="bytes")))
        error = None
        if execution.error:
            error = {
                "name": execution.error.name,
                "value": execution.error.value,
                "traceback": execution.error.traceback,
            }
        return {
            "stdout": "".join(execution.logs.stdout),
            "stderr": "".join(execution.logs.stderr),
            "result": result_text,
            "error": error,
            "charts": charts,
        }

    def run_command(self, command: str) -> dict:
        try:
            r = self.sandbox.commands.run(command, timeout=EXEC_TIMEOUT)
            return {"stdout": r.stdout, "stderr": r.stderr, "exit_code": r.exit_code}
        except Exception as e:  # E2B raises on non-zero exit codes
            return {
                "stdout": getattr(e, "stdout", ""),
                "stderr": getattr(e, "stderr", str(e)),
                "exit_code": getattr(e, "exit_code", 1),
            }

    def write_file(self, path: str, data: bytes) -> str:
        self.sandbox.files.write(path, data)
        return path

    def kill(self) -> None:
        self.sandbox.kill()


def create_sandbox(kind: str):
    """Factory used by the agents: kind is 'docker' or 'e2b'."""
    start = time.perf_counter()
    if kind == "docker":
        sandbox = DockerSandbox()
    elif kind == "e2b":
        sandbox = E2BSandbox()
    else:
        raise ValueError(f"Unknown sandbox kind: {kind!r}")
    sandbox.startup_seconds = time.perf_counter() - start  # measured for task 6
    return sandbox
