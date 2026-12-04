"""Quick check of step 3 (no LLM, free).

    uv run python -m inf443.try_tools docker
    uv run python -m inf443.try_tools e2b
"""

import asyncio
import sys

from dotenv import load_dotenv

from inf443.sandbox_agent import execute_python
from inf443.sandbox_backends import create_sandbox
from inf443.tool_registry import list_saved_tools, reset_store, save_tool
from scratch_agents.context import ExecutionContext

load_dotenv()

CAGR_TOOL = '''
def cagr(start_value: float, end_value: float, years: float) -> float:
    """Compound annual growth rate between two values over a number of years."""
    return (end_value / start_value) ** (1 / years) - 1
'''

BAD_TOOLS = {
    "top-level data": ("bad1", "values = [1, 2, 3]\ndef bad1():\n    \"\"\"x\"\"\"\n    return values"),
    "no docstring": ("bad2", "def bad2(x):\n    return x"),
    "name mismatch": ("bad3", "def other(x):\n    \"\"\"x\"\"\"\n    return x"),
    "duplicate": ("cagr", CAGR_TOOL),
}


async def main(kind: str) -> None:
    reset_store()

    print("=== Session A: create a tool and use it right away")
    ctx = ExecutionContext(code_env=create_sandbox(kind))
    print(await save_tool.execute(ctx, name="cagr", code=CAGR_TOOL,
                                  description="Compound annual growth rate."))
    print(await execute_python.execute(ctx, code="round(cagr(100, 200, 10), 4)"))

    print("\n=== Validation (all should be rejected)")
    for label, (name, code) in BAD_TOOLS.items():
        print(f"{label:15s} ->", await save_tool.execute(ctx, name=name, code=code, description="x"))
    ctx.code_env.kill()

    print("\n=== Session B: a NEW session sees the saved tool")
    ctx = ExecutionContext(code_env=create_sandbox(kind))
    print("tools loaded at startup:", ctx.code_env.loaded_tools)
    print(await list_saved_tools.execute(ctx))
    print(await execute_python.execute(ctx, code="print(f'{cagr(50, 150, 5):.2%}')"))
    print("reused in this session:", ctx.state.get("tools_reused"))
    ctx.code_env.kill()

    reset_store()  # leave tools_store empty for the real experiments


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "docker"))
