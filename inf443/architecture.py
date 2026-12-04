"""Multi-agent system with switchable parts.

    Task -> planner -> [ supervisor -> reflector ] x max 3 (loop)
                          |-- web_manager  (web_search, read_page)       via AgentTool
                          |-- code_manager (sandbox, save/list tools)    via AgentTool

Ablations for task 4 (SystemConfig flags):
- planner=False:    the supervisor gets the raw task, the reflector checks the task text.
- reflector=False:  one pass, no review loop.
- supervisor=False: fixed pipeline instead of dynamic delegation:
                    web_manager -> code_manager (code_manager writes the answer).

The loop follows the book's LoopWorkflow (max iterations + stop condition), but
each agent gets an explicit prompt (task, plan, previous answer, feedback)
instead of one shared history: this keeps contexts small and lets us switch
components off cleanly.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass

from pydantic import BaseModel

from scratch_agents.agent import Agent
from scratch_agents.tools.agent_tool import AgentTool
from scratch_agents.types import Message, ToolResult

from inf443.sandbox_agent import SandboxAgent
from inf443.tool_registry import list_saved_tools, save_tool
from inf443.tracking import TrackedLlmClient
from inf443.web_tools import read_page, web_search


@dataclass
class SystemConfig:
    model: str = "gpt-5-mini"          # any LiteLLM model, e.g. "anthropic/claude-haiku-4-5"
    sandbox: str = "docker"            # "docker" | "e2b"
    planner: bool = True
    reflector: bool = True
    supervisor: bool = True
    max_iterations: int = 3


class Verdict(BaseModel):
    approved: bool
    issues: list[str]


# ----------------------------------------------------------------------------- prompts

PLANNER_PROMPT = """You are the planner of a team that answers questions needing web research and Python.
Write a short plain-text plan (no code) for the task:
1. Numbered steps (at most 5). Mark each step [web] or [code].
2. A [code] step may only use data that an earlier [web] step provides.
3. If some data may be hard to find, add a line starting with NOTE: naming a fallback source.
4. End with a section "DONE WHEN:" listing concrete, checkable criteria taken from the task
   (which numbers must be reported, which charts must exist, which years/items are covered,
   and that sources are named).
Do not add requirements the task does not ask for. Do not specify file names: the system
saves charts automatically."""

SUPERVISOR_PROMPT = """You are the supervisor. You do not search or run code yourself; you delegate:
- web_manager: finds data on the web. Ask for exactly the data you need (items, years, units).
- code_manager: runs Python and creates charts. It cannot access the web, so include ALL
  data it needs (the full numbers) in your request.
Rules:
- Follow the plan if one is given. If reviewer feedback is given, fix exactly those issues.
- Within this attempt, retry a failed step at most once; when retrying, say which pages or
  approaches failed so they are not repeated.
- When a step works, reuse that approach for similar steps.
- Use only data returned by web_manager, never values from your own memory. If data cannot
  be found, report it as NOT FOUND.
- Nobody can answer questions: never ask the user anything or offer options. Always deliver
  the best complete answer you can.
- Finish with the final answer: the full data used (compact table, every item/year), the
  computed key numbers, a short explanation, the data sources (page titles or URLs) and the
  chart file paths that code_manager reported."""

WEB_MANAGER_PROMPT = """You are the web manager. Find the requested data with web_search and read_page.
- Budget: at most 4 web_search calls and 4 read_page calls. Stop as soon as you have the data.
- Prefer authoritative sources (official statistics, World Bank, Wikipedia tables, NASA...).
- Use read_page with a focus argument describing the data you need.
- Your final answer is a report: the requested values as compact rows (e.g. "2010: 1224.5"),
  each with the page title and URL it came from. Do not return whole pages.
- If 3 pages in a row give nothing useful, stop and answer NOT FOUND with the list of attempts.
- A partial answer is better than none: report what you found and mark the rest NOT FOUND."""

CODE_MANAGER_PROMPT = """You are the code manager. You run Python with execute_python in an isolated sandbox.
- The request starts with the list of SAVED TOOLS. Reuse a saved function instead of
  rewriting it (it is already loaded; just call it).
- Use only the data given in the request. Never invent numbers.
- Print every number you report. Create charts with matplotlib (titles, axis labels, legends).
  Charts are saved automatically when your code finishes: do not call plt.show(), plt.savefig()
  or write any files yourself.
- Build your solution from functions. Every general calculation (growth rates, CAGR, ratios,
  linear or log-log fits, unit conversions...) must be a parameterized function without
  hard-coded data. If no saved tool already does it, save that function with save_tool
  BEFORE you finish, so later tasks can reuse it. Then call it on the data.
- In your report, include only values that appeared in printed output, plus the chart paths
  from the [charts saved] lines."""

REFLECTOR_PROMPT = """You are the reflector (reviewer). Check the latest answer against the DONE WHEN
criteria (or, if there is no plan, against the task text) and the manager reports.
- Approve if every criterion is met. A clearly justified NOT FOUND is acceptable.
- Reject only for real problems: missing or wrong numbers, missing charts, missing items or
  years, missing sources, or values not supported by the manager reports.
- For each problem, quote the part of the task or criterion it violates.
- Judge content only; ignore the language and formatting of headings. Chart file names do
  not matter: a chart exists if a chart file path appears in the reports or answer.
Return your verdict with the final_answer tool."""


# ----------------------------------------------------------------------------- agents

FINISH_NOW = ("STEP LIMIT REACHED. Do not call any more tools. Write your final report now, "
              "using only the information gathered above. Mark anything missing as NOT FOUND.")


class FinishingMixin:
    """If an agent hits max_steps, ask it once more (without tools) for a final report.

    The book's Agent returns output=None at the step limit, which throws away
    everything the agent found. This keeps partial results.
    """

    async def run(self, *args, **kwargs):
        result = await super().run(*args, **kwargs)
        if result.output is not None:
            return result
        request = await self._prepare_llm_request(result.context)
        request.tool_choice = "none"  # tools stay defined (needed for the history), but unusable
        request.contents.append(Message(role="user", content=FINISH_NOW))
        response = await self.model.generate(request)
        text = next((c.content for c in response.content if isinstance(c, Message)), None)
        result.output = text or "NOT FOUND (step limit reached, no report)"
        return result


class FinishingAgent(FinishingMixin, Agent):
    pass


def saved_tools_note() -> str:
    """Saved tools are always shown to code_manager, whatever the model decides to call."""
    return ("SAVED TOOLS (already loaded in the sandbox, call them directly):\n"
            + list_saved_tools.func())


class CodeManagerTool(AgentTool):
    """AgentTool that prepends the list of saved tools to every request."""

    async def execute(self, context, **kwargs):
        kwargs["request"] = f"{saved_tools_note()}\n\nREQUEST:\n{kwargs.get('request', '')}"
        return await super().execute(context, **kwargs)


class FinishingSandboxAgent(FinishingMixin, SandboxAgent):
    pass


# ----------------------------------------------------------------------------- system

class MultiAgentSystem:
    def __init__(self, config: SystemConfig):
        self.config = config
        llm = lambda role: TrackedLlmClient(config.model, role=role)  # noqa: E731

        self.web_manager = FinishingAgent(
            model=llm("web_manager"), name="web_manager", max_steps=10,
            description="Finds data on the web and reports it with sources.",
            instructions=WEB_MANAGER_PROMPT, tools=[web_search, read_page],
        )
        self.code_manager = FinishingSandboxAgent(
            model=llm("code_manager"), name="code_manager", max_steps=10,
            description="Runs Python in a sandbox to compute results and create charts. "
                        "Include all input data in the request.",
            instructions=CODE_MANAGER_PROMPT, tools=[list_saved_tools, save_tool],
            sandbox=config.sandbox,
        )
        self.supervisor = FinishingAgent(
            model=llm("supervisor"), name="supervisor", max_steps=12,
            instructions=SUPERVISOR_PROMPT,
            tools=[AgentTool(self.web_manager), CodeManagerTool(self.code_manager)],
        )
        self.planner = Agent(model=llm("planner"), name="planner", max_steps=2,
                             instructions=PLANNER_PROMPT)
        self.reflector = Agent(model=llm("reflector"), name="reflector", max_steps=3,
                               instructions=REFLECTOR_PROMPT, output_type=Verdict)

    # -- helpers ---------------------------------------------------------------
    @staticmethod
    def _worker_prompt(task: str, plan: str | None, previous: dict | None) -> str:
        parts = [f"TASK:\n{task}"]
        if plan:
            parts.append(f"PLAN:\n{plan}")
        if previous:
            issues = "\n".join(f"- {i}" for i in previous["issues"])
            parts.append(f"YOUR PREVIOUS ANSWER:\n{previous['answer']}\n\n"
                         f"REVIEWER FEEDBACK (fix these):\n{issues}")
        return "\n\n".join(parts)

    @staticmethod
    def _manager_reports(result) -> list[str]:
        """Collect what web_manager / code_manager returned to the supervisor."""
        reports = []
        for event in result.context.events:
            for item in event.content:
                if isinstance(item, ToolResult) and item.name in ("web_manager", "code_manager"):
                    reports.append(f"[{item.name}]\n{str(item.content[0])[:3000]}")
        return reports

    async def _work(self, prompt: str) -> tuple[str, list[str]]:
        """One attempt: supervisor delegation, or the fixed pipeline without it."""
        if self.config.supervisor:
            result = await self.supervisor.run(prompt)
            return str(result.output or "No answer (step limit reached)."), self._manager_reports(result)

        web = await self.web_manager.run(prompt)
        web_report = str(web.output or "NOT FOUND (web manager gave no answer)")
        code = await self.code_manager.run(
            f"{saved_tools_note()}\n\n{prompt}\n\nDATA FROM WEB MANAGER:\n{web_report}\n\n"
            "Compute the results, create the charts and write the final answer "
            "(full data used as a compact table, key numbers, explanation, sources, chart paths)."
        )
        answer = str(code.output or "No answer (step limit reached).")
        return answer, [f"[web_manager]\n{web_report[:3000]}", f"[code_manager]\n{answer[:3000]}"]

    # -- main entry ------------------------------------------------------------
    async def run(self, task: str) -> dict:
        trace = {"config": asdict(self.config), "task": task, "iterations": []}
        start = time.perf_counter()

        plan = None
        if self.config.planner:
            plan = str((await self.planner.run(task)).output)
        trace["plan"] = plan

        previous, answer = None, None
        rounds = self.config.max_iterations if self.config.reflector else 1
        for iteration in range(1, rounds + 1):
            answer, reports = await self._work(self._worker_prompt(task, plan, previous))
            record = {"iteration": iteration, "answer": answer, "reports": reports}

            if self.config.reflector:
                criteria = f"PLAN WITH DONE WHEN:\n{plan}" if plan else "No plan: use the task text."
                review = await self.reflector.run(
                    f"TASK:\n{task}\n\n{criteria}\n\nMANAGER REPORTS:\n" + "\n\n".join(reports)
                    + f"\n\nANSWER TO REVIEW:\n{answer}"
                )
                verdict = review.output if isinstance(review.output, Verdict) else \
                    Verdict(approved=False, issues=["Reviewer gave no verdict."])
                record["verdict"] = verdict.model_dump()
                trace["iterations"].append(record)
                if verdict.approved:                      # stop condition
                    break
                previous = {"answer": answer, "issues": verdict.issues}
            else:
                trace["iterations"].append(record)

        # If never approved, keep the attempt the reviewer found the fewest problems with
        best = min(trace["iterations"],
                   key=lambda it: len(it.get("verdict", {}).get("issues", [])))
        trace["answer"] = best["answer"] if not trace["iterations"][-1].get(
            "verdict", {}).get("approved", True) else answer
        trace["approved"] = trace["iterations"][-1].get("verdict", {}).get("approved")
        trace["seconds"] = round(time.perf_counter() - start, 2)
        return trace
