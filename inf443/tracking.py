"""Measurements for the experiments: tokens, cost and sandbox time per run.

Sub-agents called through AgentTool get their own ExecutionContext, so we
cannot read their usage from the supervisor's context. Instead, every agent
uses a TrackedLlmClient that reports into one shared RunStats object.
"""

from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field

import litellm

from scratch_agents.llm import LlmClient
from scratch_agents.types import ToolCall

PROGRESS = True  # print one line per LLM call so long runs are not a black box


def _short_args(args: dict) -> str:
    """First argument value, shortened, e.g. web_search('Mount Everest height')."""
    if not args:
        return ""
    value = str(next(iter(args.values()))).replace("\n", " ")
    return repr(value[:60] + ("..." if len(value) > 60 else ""))


@dataclass
class RunStats:
    llm_calls: dict = field(default_factory=lambda: defaultdict(int))
    input_tokens: dict = field(default_factory=lambda: defaultdict(int))
    output_tokens: dict = field(default_factory=lambda: defaultdict(int))
    cost_usd: dict = field(default_factory=lambda: defaultdict(float))
    llm_errors: list = field(default_factory=list)
    sandbox_startups: list = field(default_factory=list)   # seconds
    sandbox_exec_seconds: float = 0.0
    sandbox_executions: int = 0
    sandbox_errors: int = 0

    def summary(self) -> dict:
        return {
            "llm_calls": sum(self.llm_calls.values()),
            "input_tokens": sum(self.input_tokens.values()),
            "output_tokens": sum(self.output_tokens.values()),
            "cost_usd": round(sum(self.cost_usd.values()), 5),
            "cost_by_agent": {k: round(v, 5) for k, v in self.cost_usd.items()},
            "calls_by_agent": dict(self.llm_calls),
            "llm_errors": len(self.llm_errors),
            "sandbox_sessions": len(self.sandbox_startups),
            "sandbox_startup_seconds": round(sum(self.sandbox_startups), 3),
            "sandbox_exec_seconds": round(self.sandbox_exec_seconds, 3),
            "sandbox_executions": self.sandbox_executions,
            "sandbox_errors": self.sandbox_errors,
        }


STATS = RunStats()


def reset_stats() -> None:
    global STATS
    STATS = RunStats()


def current_stats() -> RunStats:
    return STATS


class TrackedLlmClient(LlmClient):
    """LlmClient that records usage and cost under the agent's role name."""

    def __init__(self, model: str, role: str, **config):
        super().__init__(model, **config)
        self.role = role

    async def generate(self, request):
        start = time.perf_counter()
        response = await super().generate(request)
        stats = current_stats()
        stats.llm_calls[self.role] += 1
        if PROGRESS:
            elapsed = time.perf_counter() - start
            actions = [f"{c.name}({_short_args(c.arguments)})" for c in response.content
                       if isinstance(c, ToolCall)] or ["answer"]
            print(f"  {time.strftime('%H:%M:%S')} [{self.role:12s}] {elapsed:5.1f}s -> "
                  + ", ".join(actions), flush=True)
        if response.error_message:
            stats.llm_errors.append(f"{self.role}: {response.error_message[:200]}")
            if PROGRESS:
                print(f"  !! {self.role} LLM error: {response.error_message[:200]}", flush=True)
            return response
        usage = response.usage_metadata
        prompt, completion = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
        stats.input_tokens[self.role] += prompt
        stats.output_tokens[self.role] += completion
        try:
            p_cost, c_cost = litellm.cost_per_token(
                model=self.model, prompt_tokens=prompt, completion_tokens=completion
            )
            stats.cost_usd[self.role] += p_cost + c_cost
        except Exception:
            pass  # unknown model price: tokens are still recorded
        return response
