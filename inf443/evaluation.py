"""Scoring answers (based on chapter 10: requirement compliance + pass rate).

For each question we have criteria with verified reference values
(questions.json). An LLM judge decides which criteria the answer meets; the
chart check is done in code (does a chart file that the answer names exist?).

Metrics per answer
- compliance: share of all criteria met (including the chart check)
- correct:    all "numeric" criteria met AND a chart exists  -> accuracy
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from pydantic import BaseModel

from scratch_agents.agent import Agent
from inf443.tracking import TrackedLlmClient

QUESTIONS_FILE = Path(__file__).resolve().parent / "questions.json"
JUDGE_MODEL = "gpt-5-mini"  # same judge for every configuration, so scores are comparable

JUDGE_PROMPT = """You grade answers produced by an AI system. For each numbered criterion, decide
strictly whether the ANSWER meets it. Use only what the answer states; the reference
values are given inside the criteria. Accept small rounding differences and values inside
the stated tolerance. A value that is missing counts as not met.
Return one boolean per criterion, in the same order, and one short note per criterion."""


class Grade(BaseModel):
    met: list[bool]
    notes: list[str]


def load_questions() -> list[dict]:
    return json.loads(QUESTIONS_FILE.read_text())


def existing_charts(text: str) -> list[str]:
    """Absolute .png paths mentioned in the text that really exist on disk."""
    paths = re.findall(r"(/[^\s\"'`)*]+?\.png)", text or "")
    return sorted({p for p in paths if Path(p).is_file()})


def trace_reports(trace: dict | None) -> str:
    """All manager reports of a run (code_manager prints the full chart paths there)."""
    if not trace:
        return ""
    return "\n".join(r for it in trace.get("iterations", []) for r in it.get("reports", []))


async def grade_answer(question: dict, answer: str, reports: str = "") -> dict:
    """Grade an answer. `reports` = manager reports, used to find the charts the run produced."""
    criteria = question["criteria"]
    judge = Agent(
        model=TrackedLlmClient(JUDGE_MODEL, role="judge"), name="judge",
        instructions=JUDGE_PROMPT, output_type=Grade, max_steps=3,
    )
    numbered = "\n".join(f"{i}. {c['text']}" for i, c in enumerate(criteria, 1))
    result = await judge.run(
        f"QUESTION:\n{question['task']}\n\nCRITERIA:\n{numbered}\n\nANSWER:\n{answer}"
    )
    grade = result.output if isinstance(result.output, Grade) else None
    if grade is None or len(grade.met) != len(criteria):
        met, notes = [False] * len(criteria), ["judge failed"] * len(criteria)
    else:
        met, notes = grade.met, grade.notes

    # Charts: the run must have produced at least one chart file (checked on disk).
    # Whether the final answer names a correct path is recorded separately.
    charts_in_answer = existing_charts(answer)
    charts = sorted(set(charts_in_answer) | set(existing_charts(reports)))
    checks = [{"kind": c["kind"], "criterion": c["text"], "met": m, "note": n}
              for c, m, n in zip(criteria, met, notes)]
    checks.append({"kind": "chart", "criterion": "The run produced at least one chart file.",
                   "met": bool(charts), "note": ", ".join(charts) or "no chart file found"})

    numeric_ok = all(c["met"] for c in checks if c["kind"] == "numeric")
    return {
        "correct": numeric_ok and bool(charts),
        "compliance": round(sum(c["met"] for c in checks) / len(checks), 3),
        "checks": checks,
        "charts": charts,
        "chart_path_in_answer": bool(charts_in_answer),  # extra quality signal for the report
    }
