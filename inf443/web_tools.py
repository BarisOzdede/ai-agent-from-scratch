"""Web tools for web_manager: search and read pages (Tavily).

We call tavily-python directly instead of the MCP server, so no Node.js is
needed and the version is pinned in uv.lock (reproducible experiments).

read_page keeps the token cost down: long pages are filtered to the tables
and to the lines that mention the words in `focus`.
"""

from __future__ import annotations

import os
import re

from tavily import TavilyClient

from scratch_agents.tools.base import tool

MAX_PAGE_CHARS = 8_000

# Pages already downloaded during the current question (cleared before each question,
# so every experiment run starts from the same state).
_PAGE_CACHE: dict[str, str] = {}


def clear_page_cache() -> None:
    _PAGE_CACHE.clear()


def _client() -> TavilyClient:
    return TavilyClient(api_key=os.environ["TAVILY_API_KEY"])


@tool(name="web_search", description="Search the web. Returns titles, URLs and short snippets.")
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web with Tavily.

    Args:
        query: Search query
        max_results: Number of results (1-8)
    """
    try:
        response = _client().search(query=query, max_results=max(1, min(max_results, 8)))
    except Exception as e:
        return f"Search error: {e}"
    results = response.get("results", [])
    if not results:
        return "No results."
    return "\n\n".join(
        f"[{i}] {r.get('title', '')}\nURL: {r.get('url', '')}\n{(r.get('content') or '')[:400]}"
        for i, r in enumerate(results, 1)
    )


def _filter_page(text: str, focus: str) -> str:
    """Keep markdown tables and lines that mention the focus words."""
    if len(text) <= MAX_PAGE_CHARS:
        return text
    words = [w.lower() for w in re.findall(r"\w{3,}", focus)]
    kept = []
    for line in text.splitlines():
        is_table = line.lstrip().startswith("|")
        mentions_focus = any(w in line.lower() for w in words)
        if is_table or mentions_focus:
            kept.append(line)
    filtered = "\n".join(kept)
    return filtered[:MAX_PAGE_CHARS] + (
        "\n... [page truncated]" if len(filtered) > MAX_PAGE_CHARS else ""
    )


@tool(
    name="read_page",
    description="Read a web page as markdown. Long pages are filtered to tables "
                "and lines related to `focus`.",
)
def read_page(url: str, focus: str = "") -> str:
    """Fetch and extract a web page.

    Args:
        url: Page URL
        focus: Keywords describing the data you need (used to filter long pages)
    """
    if url not in _PAGE_CACHE:
        try:
            response = _client().extract(urls=[url], format="markdown")
        except Exception as e:
            return f"EMPTY PAGE (error: {e})"
        results = response.get("results", [])
        if not results or not results[0].get("raw_content"):
            return "EMPTY PAGE (no content could be extracted)"
        _PAGE_CACHE[url] = results[0]["raw_content"]
    content = _PAGE_CACHE[url]
    title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else url
    return f"PAGE TITLE: {title}\nURL: {url}\n\n{_filter_page(content, focus)}"
