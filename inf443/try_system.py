"""Run the multi-agent system once on one question (real LLM calls).

    uv run python -m inf443.try_system
    uv run python -m inf443.try_system --sandbox e2b --no-reflector "your question"

Flags: --model NAME  --sandbox docker|e2b  --no-planner  --no-reflector  --no-supervisor
The full trace is saved to inf443/outputs/traces/.
"""

import asyncio
import json
import sys
from datetime import datetime

from dotenv import load_dotenv

from inf443.architecture import MultiAgentSystem, SystemConfig
from inf443.sandbox_backends import OUTPUTS_DIR
from inf443.tracking import current_stats, reset_stats

load_dotenv()

DEFAULT_QUESTION = ("Find the heights of the 5 highest mountains in the world and show how many "
                    "Mount Ararat (5,137 m) each equals, as a bar chart.")


def parse_args(argv: list[str]) -> tuple[SystemConfig, str]:
    config, words, i = SystemConfig(), [], 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--model":
            config.model, i = argv[i + 1], i + 1
        elif arg == "--sandbox":
            config.sandbox, i = argv[i + 1], i + 1
        elif arg.startswith("--no-"):
            setattr(config, arg[5:], False)
        else:
            words.append(arg)
        i += 1
    return config, " ".join(words) or DEFAULT_QUESTION


async def main() -> None:
    config, question = parse_args(sys.argv[1:])
    print(f"Config: {config}\nQuestion: {question}\n")
    reset_stats()
    trace = await MultiAgentSystem(config).run(question)
    trace["stats"] = current_stats().summary()

    if trace["plan"]:
        print("=== PLAN\n" + trace["plan"])
    for it in trace["iterations"]:
        print(f"\n=== ITERATION {it['iteration']}  verdict: {it.get('verdict', 'no reflector')}")
    print("\n=== ANSWER\n" + trace["answer"])
    print("\n=== STATS\n" + json.dumps(trace["stats"], indent=2) + f"\nseconds: {trace['seconds']}")

    out = OUTPUTS_DIR / "traces"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"trace_{datetime.now():%Y%m%d_%H%M%S}.json"
    path.write_text(json.dumps(trace, indent=2, ensure_ascii=False, default=str))
    print(f"\nTrace saved to {path}")


if __name__ == "__main__":
    asyncio.run(main())
