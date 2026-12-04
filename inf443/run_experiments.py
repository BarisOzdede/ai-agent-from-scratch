"""Run all experiments (tasks 4, 5, 6) and save one JSON file per answer.

    uv run python -m inf443.run_experiments                 # run everything (resumes)
    uv run python -m inf443.run_experiments --only e2b      # one configuration
    uv run python -m inf443.run_experiments --status        # progress table
    uv run python -m inf443.run_experiments --regrade       # re-score saved answers only

Long runs (recommended, survives closing the terminal):
    nohup uv run python -m inf443.run_experiments > inf443/results/run.log 2>&1 &
    tail -f inf443/results/run.log                          # watch live (Ctrl+C stops watching only)

Resuming: answers already saved in inf443/results/<config>/<question>.json are
skipped, and the configuration's saved tools are restored, so nothing runs twice.
"""

from __future__ import annotations

import asyncio
import json
import shutil
import sys
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from inf443.architecture import MultiAgentSystem, SystemConfig
from inf443.evaluation import grade_answer, load_questions, trace_reports
from inf443.sandbox_backends import TOOLS_DIR
from inf443.tool_registry import load_registry, reset_store
from inf443.tracking import current_stats, reset_stats
from inf443.web_tools import clear_page_cache

load_dotenv()

RESULTS_DIR = Path(__file__).resolve().parent / "results"
QUESTION_TIMEOUT = 15 * 60  # seconds

# Order matters: the two configurations never tested end-to-end run first,
# so problems with Anthropic or E2B show up early.
EXPERIMENTS: dict[str, SystemConfig] = {
    "claude_haiku":  SystemConfig(model="anthropic/claude-haiku-4-5"),     # task 5
    "e2b":           SystemConfig(sandbox="e2b"),                          # task 6
    "full_r1":       SystemConfig(),                                       # baseline
    "no_planner":    SystemConfig(planner=False),                          # task 4
    "no_reflector":  SystemConfig(reflector=False),                        # task 4
    "no_supervisor": SystemConfig(supervisor=False),                       # task 4
    "full_r2":       SystemConfig(),                                       # repeat
    "full_r3":       SystemConfig(),                                       # repeat
}


def log(message: str) -> None:
    print(f"{datetime.now():%H:%M:%S} {message}", flush=True)


def restore_tools(config_dir: Path) -> None:
    """Every configuration starts with no tools; on resume, with its own saved tools."""
    reset_store()
    saved = config_dir / "tools"
    if saved.exists():
        shutil.copytree(saved, TOOLS_DIR, dirs_exist_ok=True)


def snapshot_tools(config_dir: Path) -> None:
    target = config_dir / "tools"
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(TOOLS_DIR, target, ignore=shutil.ignore_patterns(".gitkeep"))


async def run_one(name: str, config: SystemConfig, question: dict, out_file: Path) -> dict:
    reset_stats()
    clear_page_cache()
    uses_before = {k: v["uses"] for k, v in load_registry().items()}
    start = time.perf_counter()
    status, trace = "ok", None
    try:
        trace = await asyncio.wait_for(MultiAgentSystem(config).run(question["task"]),
                                       timeout=QUESTION_TIMEOUT)
    except asyncio.TimeoutError:
        status = "timeout"
    except Exception as e:  # keep going with the other runs
        status = f"error: {type(e).__name__}: {e}"
    seconds = round(time.perf_counter() - start, 2)
    stats = current_stats().summary()

    registry = load_registry()
    answer = trace["answer"] if trace else ""
    grade = await grade_answer(question, answer, trace_reports(trace)) if trace else {
        "correct": False, "compliance": 0.0, "checks": [], "charts": []}
    record = {
        "config_name": name, "config": asdict(config), "question_id": question["id"],
        "status": status, "seconds": seconds, "stats": stats,
        "judge_cost_usd": round(current_stats().cost_usd.get("judge", 0.0), 5),
        "tools_created": [k for k in registry if k not in uses_before],
        "tools_reused": [k for k, v in registry.items() if v["uses"] > uses_before.get(k, 0)
                         and k in uses_before],
        "grade": grade, "trace": trace, "finished_at": datetime.now().isoformat(timespec="seconds"),
    }
    out_file.write_text(json.dumps(record, indent=2, ensure_ascii=False, default=str))
    return record


async def run_all(only: str | None) -> None:
    questions = load_questions()
    for name, config in EXPERIMENTS.items():
        if only and name != only:
            continue
        config_dir = RESULTS_DIR / name
        config_dir.mkdir(parents=True, exist_ok=True)
        restore_tools(config_dir)
        for q in questions:
            out_file = config_dir / f"{q['id']}.json"
            if out_file.exists():
                log(f"[{name}] {q['id']} already done, skipping")
                continue
            log(f"[{name}] {q['id']} START")
            r = await run_one(name, config, q, out_file)
            snapshot_tools(config_dir)
            log(f"[{name}] {q['id']} DONE status={r['status']} correct={r['grade']['correct']} "
                f"compliance={r['grade']['compliance']} time={r['seconds']}s "
                f"cost=${r['stats']['cost_usd']} tools+={r['tools_created']} reused={r['tools_reused']}")
    log("ALL DONE")


def print_status() -> None:
    questions = [q["id"] for q in load_questions()]
    print(f"{'config':15s} " + " ".join(f"{q[:2]:>7s}" for q in questions) + "   cost")
    total = 0.0
    for name in EXPERIMENTS:
        cells, cost = [], 0.0
        for q in questions:
            f = RESULTS_DIR / name / f"{q}.json"
            if not f.exists():
                cells.append("-")
                continue
            r = json.loads(f.read_text())
            cost += r["stats"]["cost_usd"] + r.get("judge_cost_usd", 0)
            mark = "OK" if r["grade"]["correct"] else ("x" if r["status"] == "ok" else "ERR")
            cells.append(f"{mark}/{r['grade']['compliance']:.2f}")
        total += cost
        print(f"{name:15s} " + " ".join(f"{c:>7s}" for c in cells) + f"  ${cost:.2f}")
    print(f"\nOK = correct, x = wrong, ERR = timeout/error; number = compliance. Total ${total:.2f}")


async def regrade_all() -> None:
    """Grade every saved answer again with the current questions.json (no system runs)."""
    questions = {q["id"]: q for q in load_questions()}
    for f in sorted(RESULTS_DIR.glob("*/*.json")):
        r = json.loads(f.read_text())
        if not r.get("trace"):
            continue
        reset_stats()
        r["grade"] = await grade_answer(questions[r["question_id"]], r["trace"]["answer"],
                                        trace_reports(r["trace"]))
        r["judge_cost_usd"] = round(current_stats().cost_usd.get("judge", 0.0), 5)
        f.write_text(json.dumps(r, indent=2, ensure_ascii=False, default=str))
        log(f"regraded {f.parent.name}/{f.stem}: correct={r['grade']['correct']} "
            f"compliance={r['grade']['compliance']}")


if __name__ == "__main__":
    if "--status" in sys.argv:
        print_status()
    elif "--regrade" in sys.argv:
        asyncio.run(regrade_all())
    else:
        only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
        asyncio.run(run_all(only))
