"""Crew orchestrator tests — use stubbed search/scrape, no network."""
from __future__ import annotations

from unittest.mock import patch

from researcher_assistant.crew import FallbackRunner, ResearchCrew
from researcher_assistant.tools.scrape import ScrapeResult
from researcher_assistant.tools.search import SearchResult


def _stub_search_results() -> list[SearchResult]:
    return [
        SearchResult(
            title="Great overview",
            url="https://example.com/a",
            snippet="Overview of the topic. Key points covered.",
        ),
        SearchResult(
            title="Deep dive",
            url="https://example.com/b",
            snippet="Technical deep dive. Includes benchmarks.",
        ),
    ]


def test_fallback_runner_runs_end_to_end(minimal_config):
    runner = FallbackRunner(minimal_config, force_no_llm=True)
    with patch.object(runner.search, "run", return_value=_stub_search_results()):
        report = runner.run("agentic AI systems")

    assert report.title.startswith("Research Report:")
    assert "agentic AI systems" in report.title
    assert len(report.sections) == minimal_config.research.max_subtopics
    assert report.markdown
    assert "# Research Report:" in report.markdown
    assert "## Executive Summary" in report.markdown


def test_research_crew_uses_fallback_when_dry_run(minimal_config):
    crew = ResearchCrew(minimal_config, dry_run=True)
    assert crew.runner_name == "FallbackRunner"

    with patch(
        "researcher_assistant.crew.SearchTool.run",
        return_value=_stub_search_results(),
    ):
        report = crew.run("RAG systems")
    assert "RAG systems" in report.title
    assert report.sections


def test_research_crew_selects_fallback_without_crewai(minimal_config):
    # minimal_config uses provider=fallback, so llm_available is False
    # → ResearchCrew should pick FallbackRunner
    crew = ResearchCrew(minimal_config, dry_run=False)
    assert crew.runner_name == "FallbackRunner"


def test_fallback_runner_scrape_skipped_when_top_n_zero(minimal_config):
    """scrape_top_n=0 means no scraping happens."""
    runner = FallbackRunner(minimal_config, force_no_llm=True)
    with patch.object(
        runner.scrape, "run", return_value=ScrapeResult(url="x", ok=False)
    ) as scrape_mock, patch.object(
        runner.search, "run", return_value=_stub_search_results()
    ):
        runner.run("topic")
    scrape_mock.assert_not_called()


def test_report_has_deduplicated_sources(minimal_config):
    # Two subtopics yielding same URLs — the all_sources list should dedupe.
    runner = FallbackRunner(minimal_config, force_no_llm=True)
    dup_results = [
        SearchResult(title="X", url="https://example.com/same", snippet="a"),
        SearchResult(title="Y", url="https://example.com/same", snippet="b"),
    ]
    with patch.object(runner.search, "run", return_value=dup_results):
        report = runner.run("topic")

    urls = [s.url for s in report.all_sources]
    assert len(urls) == len(set(urls))


def test_fallback_runner_handles_empty_search(minimal_config):
    runner = FallbackRunner(minimal_config, force_no_llm=True)
    with patch.object(runner.search, "run", return_value=[]):
        report = runner.run("ghost topic")
    assert report.sections
    # Each section should mention no evidence
    for sec in report.sections:
        assert "No evidence" in sec.body or not sec.sources
