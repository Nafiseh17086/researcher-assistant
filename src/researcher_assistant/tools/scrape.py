"""Lightweight web-page scraper.

Fetches a URL with httpx and extracts visible text with BeautifulSoup.
Failures return an empty ScrapeResult — never raises — so the pipeline
keeps moving even if one source is down.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from researcher_assistant.tools.base import Tool

log = logging.getLogger(__name__)


@dataclass
class ScrapeResult:
    url: str
    title: str = ""
    text: str = ""
    ok: bool = True
    error: str = ""


class ScrapeTool(Tool):
    name = "fetch_page"
    description = "Fetch a web page and extract its visible text."

    def __init__(self, timeout: float = 10.0, max_chars: int = 8000) -> None:
        self.timeout = timeout
        self.max_chars = max_chars

    def run(self, url: str) -> ScrapeResult:  # type: ignore[override]
        if not url or not url.startswith(("http://", "https://")):
            return ScrapeResult(url=url, ok=False, error="invalid URL")

        try:
            import httpx
            from bs4 import BeautifulSoup
        except ImportError as e:  # pragma: no cover
            return ScrapeResult(url=url, ok=False, error=f"missing deps: {e}")

        try:
            with httpx.Client(
                timeout=self.timeout,
                follow_redirects=True,
                headers={"User-Agent": "researcher-assistant/0.1"},
            ) as client:
                r = client.get(url)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")

            for tag in soup(["script", "style", "nav", "footer", "aside", "noscript"]):
                tag.decompose()

            title = ""
            if soup.title and soup.title.string:
                title = soup.title.string.strip()
            text = " ".join(soup.get_text(separator=" ").split())
            return ScrapeResult(
                url=url,
                title=title,
                text=text[: self.max_chars],
                ok=True,
            )
        except Exception as e:  # noqa: BLE001
            log.warning("Scrape failed for %s: %s", url, e)
            return ScrapeResult(url=url, ok=False, error=str(e))
