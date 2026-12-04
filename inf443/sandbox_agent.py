"""Connects our sandboxes to the book's Agent class.

The book's Agent only knows E2B (code_execution="e2b"). Instead of editing
scratch_agents, we extend it:

- `execute_python` is a tool that works with any backend from sandbox_backends.
- `SandboxAgent` creates the chosen sandbox before the run and the book's
  Agent.run() already kills it at the end (it calls context.code_env.kill()).
"""

from __future__ import annotations

import time

from scratch_agents.agent import Agent
from scratch_agents.context import AgentResult, ExecutionContext
from scratch_agents.tools.base import tool

from inf443.sandbox_backends import create_sandbox
from inf443.tool_registry import record_usage
from inf443.tracking import current_stats


def format_execution(output: dict) -> str:
    """Turn a run_code result into compact text for the LLM."""
    parts = []
    if output["stdout"]:
        parts.append(f"[stdout]\n{output['stdout'].rstrip()}")
    if output["stderr"]:
        parts.append(f"[stderr]\n{output['stderr'].rstrip()}")
    if output["result"] is not None:
        parts.append(f"[result]\n{output['result']}")
    if output["charts"]:
        parts.append("[charts saved]\n" + "\n".join(output["charts"]))
    if output["error"]:
        err = output["error"]
        tb_tail = "\n".join(err["traceback"].strip().splitlines()[-4:])
        parts.append(f"[error] {err['name']}: {err['value']}\n{tb_tail}")
    return "\n\n".join(parts) if parts else "[no output]"


@tool(
    name="execute_python",
    description=(
        "Execute Python code in an isolated sandbox. Variables persist between calls. "
        "numpy, pandas, matplotlib, scipy and scikit-learn are installed. "
        "Use print() to see values. Matplotlib figures are saved automatically; "
        "do not call plt.show()."
    ),
)
def execute_python(context: ExecutionContext, code: str) -> str:
    """Run Python code in the sandbox attached to this execution.

    Args:
        code: Python source code to execute
    """
    if context.code_env is None:
        return "Error: no sandbox is attached to this agent."
    used = record_usage(code)  # counts reuse of saved tools
    if used:
        context.state.setdefault("tools_reused", []).extend(used)
    start = time.perf_counter()
    output = context.code_env.run_code(code)
    stats = current_stats()  # measured for task 6 (E2B vs Docker speed)
    stats.sandbox_exec_seconds += time.perf_counter() - start
    stats.sandbox_executions += 1
    stats.sandbox_errors += output["error"] is not None
    return format_execution(output)


class SandboxAgent(Agent):
    """Agent with a Docker or E2B sandbox (sandbox='docker' | 'e2b')."""

    def __init__(self, *args, sandbox: str = "docker", **kwargs):
        tools = list(kwargs.pop("tools", None) or [])
        tools.append(execute_python)
        super().__init__(*args, tools=tools, **kwargs)  # code_execution stays None
        self.sandbox_kind = sandbox

    async def run(self, user_input: str | None = None, context: ExecutionContext | None = None,
                  **kwargs) -> AgentResult:
        if context is None:
            context = ExecutionContext()
        if context.code_env is None:
            context.code_env = create_sandbox(self.sandbox_kind)
            # remembered for the experiment logs (task 6: speed comparison)
            context.state.setdefault("sandbox_startup_seconds", []).append(
                context.code_env.startup_seconds
            )
            current_stats().sandbox_startups.append(context.code_env.startup_seconds)
        # Agent.run() closes the sandbox in its `finally` block
        return await super().run(user_input, context=context, **kwargs)
