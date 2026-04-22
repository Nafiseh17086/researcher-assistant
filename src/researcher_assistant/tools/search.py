"""Web search tool — DuckDuckGo by default with deterministic offline fallback."""
from __future__ import annotations

import logging
from dataclasses import dataclass

from researcher_assistant.tools.base import Tool

log = logging.getLogger(__name__)


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str = ""


class SearchTool(Tool):
    name = "web_search"
    description = "Search the web and return a list of title/url/snippet results."

    def __init__(self, max_results: int = 5, language: str = "en") -> None:
        self.max_results = max_results
        self.language = language

    def run(self, query: str) -> list[SearchResult]:  # type: ignore[override]
        log.info("Searching: %s", query)
        try:
            try:
                from ddgs import DDGS  # type: ignore
            except ImportError:
                from duckduckgo_search import DDGS  # type: ignore

            with DDGS() as ddgs:
                raw = list(
                    ddgs.text(query, region=self.language, max_results=self.max_results)
                )
            results = [
                SearchResult(
                    title=(r.get("title") or "").strip(),
                    url=(r.get("href") or r.get("url") or "").strip(),
                    snippet=(r.get("body") or "").strip(),
                )
                for r in raw
                if (r.get("href") or r.get("url"))
            ]
            if results:
                return results
            log.info("DDG returned no results; using placeholder")
            return _placeholder(query, self.max_results)
        except Exception as e:
            log.warning("DDG search failed (%s); using placeholder", e)
            return _placeholder(query, self.max_results)


def _placeholder(query: str, n: int) -> list[SearchResult]:
    return [
        SearchResult(
            title=f"Placeholder result {i + 1} for '{query}'",
            url=f"https://example.com/search/{i + 1}",
            snippet=(
                f"This is an offline placeholder snippet about '{query}'. "
                "Install ddgs and enable network access for live results."
            ),
        )
        for i in range(n)
    ]
