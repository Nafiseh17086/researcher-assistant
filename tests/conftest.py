"""Shared pytest fixtures."""
from __future__ import annotations

from pathlib import Path

import pytest

from researcher_assistant.config import Config, LLMConfig, OutputConfig, ResearchConfig
from researcher_assistant.tools.search import SearchResult


@pytest.fixture
def minimal_config() -> Config:
    return Config(
        research=ResearchConfig(
            max_subtopics=2, results_per_subtopic=2, scrape_top_n=0
        ),
        llm=LLMConfig(provider="fallback", model="none"),
        output=OutputConfig(format="markdown", include_sources=True),
    )


@pytest.fixture
def configs_dir() -> Path:
    return Path(__file__).parent.parent / "configs"


@pytest.fixture
def stub_search_results() -> list[SearchResult]:
    return [
        SearchResult(
            title="A great overview",
            url="https://example.com/a",
            snippet="This explains the topic well. It also covers tradeoffs.",
        ),
        SearchResult(
            title="Technical deep dive",
            url="https://example.com/b",
            snippet="Deep technical content about the subject. Includes benchmarks.",
        ),
    ]
