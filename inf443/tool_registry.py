"""Dynamic tool creation: agents write reusable functions and save them as tools.

Flow
1. The code agent writes a general, reusable Python function.
2. It calls `save_tool`. The HOST validates the code (not the sandbox) and
   writes it to tools_store/<name>.py and registry.json.
3. The function is also loaded into the current sandbox session, so it can be
   used immediately.
4. Every new sandbox session loads all files in tools_store/ automatically
   (Docker: read-only volume mount, E2B: uploaded at session start).
5. `list_saved_tools` shows the agent what already exists, so it can reuse it.

Security: inside the Docker container /tools is mounted read-only, so code
running in the sandbox can call the tools but can never modify them. Only the
validated `save_tool` path on the host can add a tool.
"""

from __future__ import annotations

import ast
import json
import keyword
import re
import shutil
from datetime import datetime
from pathlib import Path

from scratch_agents.context import ExecutionContext
from scratch_agents.tools.base import tool

from inf443.sandbox_backends import TOOLS_DIR

REGISTRY_FILE = TOOLS_DIR / "registry.json"
ALLOWED_TOP_LEVEL = (ast.Import, ast.ImportFrom, ast.FunctionDef)


def load_registry() -> dict:
    if REGISTRY_FILE.exists():
        return json.loads(REGISTRY_FILE.read_text())
    return {}


def _write_registry(registry: dict) -> None:
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    REGISTRY_FILE.write_text(json.dumps(registry, indent=2, ensure_ascii=False))


def validate_tool_code(name: str, code: str) -> str | None:
    """Return an error message, or None if the code is an acceptable tool."""
    if not name.isidentifier() or keyword.iskeyword(name):
        return f"'{name}' is not a valid Python function name."
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"Syntax error: {e}"
    for node in tree.body:
        is_docstring = isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
        if not (isinstance(node, ALLOWED_TOP_LEVEL) or is_docstring):
            return ("Only imports and function definitions are allowed at the top level "
                    f"(found {type(node).__name__} on line {node.lineno}).")
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    if name not in functions:
        return f"The code must define a function named '{name}'."
    if not ast.get_docstring(functions[name]):
        return f"Function '{name}' needs a docstring explaining what it does."
    return None


def _signature(code: str, name: str) -> str:
    func = next(n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return f"{name}({ast.unparse(func.args)})"


def record_usage(code: str) -> list[str]:
    """Count calls to saved tools in executed code (evidence of reuse for the report)."""
    registry = load_registry()
    used = [name for name in registry if re.search(rf"\b{re.escape(name)}\s*\(", code)]
    for name in used:
        registry[name]["uses"] += 1
    if used:
        _write_registry(registry)
    return used


def reset_store(archive_to: Path | None = None) -> None:
    """Start an experiment with no tools; optionally keep a copy of the old ones."""
    if archive_to is not None and TOOLS_DIR.exists():
        shutil.copytree(TOOLS_DIR, archive_to, dirs_exist_ok=True)
    for path in TOOLS_DIR.glob("*.py"):
        path.unlink()
    REGISTRY_FILE.unlink(missing_ok=True)


@tool(
    name="list_saved_tools",
    description="List reusable Python functions saved by earlier tasks. "
                "They are already loaded in the sandbox and can be called directly.",
)
def list_saved_tools() -> str:
    registry = load_registry()
    if not registry:
        return "No saved tools yet."
    return "\n".join(
        f"- {info['signature']}: {info['description']}" for info in registry.values()
    )


@tool(
    name="save_tool",
    description=(
        "Save a general, reusable Python function as a tool for future tasks. "
        "Only save functions that are parameterized (no hard-coded data) and "
        "useful beyond the current question. The code may contain only imports "
        "and function definitions, and the function needs a docstring."
    ),
)
def save_tool(context: ExecutionContext, name: str, code: str, description: str) -> str:
    """Validate and save a function as a reusable tool.

    Args:
        name: Function name (must match the def in the code)
        code: Python source with imports and the function definition
        description: One sentence on what the tool does
    """
    error = validate_tool_code(name, code)
    if error:
        return f"Tool not saved: {error}"

    registry = load_registry()
    if name in registry:
        return f"Tool not saved: '{name}' already exists. Reuse it or choose another name."

    # Make sure it actually loads before saving it for everyone
    if context.code_env is not None:
        check = context.code_env.run_code(code)
        if check["error"]:
            return f"Tool not saved: loading failed with {check['error']['name']}: {check['error']['value']}"

    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    (TOOLS_DIR / f"{name}.py").write_text(code.strip() + "\n")
    registry[name] = {
        "signature": _signature(code, name),
        "description": description,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "uses": 0,
    }
    _write_registry(registry)
    return f"Saved tool {registry[name]['signature']}. It is available now and in future tasks."
