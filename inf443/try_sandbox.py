import asyncio
import sys
import time

from dotenv import load_dotenv

from inf443.sandbox_agent import SandboxAgent, format_execution
from inf443.sandbox_backends import create_sandbox
from scratch_agents.llm import LlmClient

load_dotenv()


def check_backend(kind: str) -> None:
    sb = create_sandbox(kind)
    print(f"[{kind}] session {sb.session_id} started in {sb.startup_seconds:.2f}s, "
          f"tools loaded: {sb.loaded_tools}")
    try:
        steps = {
            "state (1/2)": "x = 21",
            "state (2/2)": "x * 2",
            "chart": "import matplotlib.pyplot as plt\nplt.plot([1, 4, 9])\nplt.title('test')",
            "error": "1 / 0",
        }
        for label, code in steps.items():
            start = time.perf_counter()
            out = sb.run_code(code)
            print(f"\n--- {label} ({time.perf_counter() - start:.2f}s)\n{format_execution(out)}")
        print("\n--- command\n", sb.run_command("python --version"))
    finally:
        sb.kill()
        print(f"\n[{kind}] session closed")


async def check_agent(kind: str) -> None:
    agent = SandboxAgent(
        model=LlmClient(model="gpt-5-mini"),
        instructions="Use execute_python for every calculation.",
        sandbox=kind,
        max_steps=5,
    )
    result = await agent.run("What is the sum of the squares of the integers from 1 to 100?")
    print("\nAgent answer:", result.output, "(expected 338350)")


if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "docker"
    check_backend(kind)
    if "--agent" in sys.argv:
        asyncio.run(check_agent(kind))
