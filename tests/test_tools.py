"""Tool tests — uses placeholders / mocks to avoid network."""
from __future__ import annotations

from unittest.mock import patch

from researcher_assistant.tools.scrape import ScrapeResult, ScrapeTool
from researcher_assistant.tools.search import SearchResult, SearchTool


def test_search_tool_fallback_when_no_ddg():
    # If duckduckgo-search isn't installed, or fails, we get placeholders.
    t = SearchTool(max_results=3)
    # Force the fallback path by patching DDGS to raise
    with patch("researcher_assistant.tools.search.DDGS", create=True) as ddgs:
        ddgs.side_effect = RuntimeError("no network")
        results = t.run("hello world")
    assert len(results) == 3
    assert all(isinstance(r, SearchResult) for r in results)
    assert all("placeholder" in r.title.lower() for r in results)


def test_scrape_tool_rejects_invalid_url():
    t = ScrapeTool()
    out = t.run("not-a-url")
    assert isinstance(out, ScrapeResult)
    assert out.ok is False
    assert "invalid" in out.error.lower()


def test_scrape_tool_handles_http_error():
    t = ScrapeTool()
    # Patch httpx.Client.get to raise so we test error handling
    with patch("httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.side_effect = RuntimeError(
            "boom"
        )
        out = t.run("https://example.com/x")
    assert out.ok is False
    assert "boom" in out.error
