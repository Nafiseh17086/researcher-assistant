"""Report renderer tests."""
from __future__ import annotations

from researcher_assistant.report import (
    Report,
    ReportSection,
    Source,
    dedupe_sources,
    render_report,
)


def _sample_report() -> Report:
    s1 = Source(title="Source One", url="https://example.com/1", snippet="sn1")
    s2 = Source(title="Source Two", url="https://example.com/2", snippet="sn2")
    return Report(
        topic="test",
        title="Research Report: test",
        summary="A short summary.",
        sections=[
            ReportSection(heading="A", body="Section A body.", sources=[s1]),
            ReportSection(heading="B", body="Section B body.", sources=[s2]),
        ],
        all_sources=[s1, s2],
    )


def test_dedupe_sources_by_url():
    s1 = Source(title="x", url="https://example.com/a")
    s2 = Source(title="y", url="https://example.com/a")  # duplicate
    s3 = Source(title="z", url="https://example.com/b")
    out = dedupe_sources([s1, s2, s3])
    assert len(out) == 2
    assert {s.url for s in out} == {"https://example.com/a", "https://example.com/b"}


def test_render_report_markdown():
    r = _sample_report()
    md = render_report(r, include_sources=True, generated_at="2026-04-22")
    assert "# Research Report: test" in md
    assert "## Executive Summary" in md
    assert "## A" in md
    assert "## B" in md
    assert "## Sources" in md
    assert "https://example.com/1" in md
    assert "https://example.com/2" in md


def test_render_without_sources_list():
    r = _sample_report()
    md = render_report(r, include_sources=False)
    # Per-section "Sources for this section" still shows, but the bottom
    # global Sources section should be hidden.
    lines = md.splitlines()
    # There should be no "## Sources" at the very end of the doc
    assert not any(line.strip() == "## Sources" for line in lines)


def test_report_write(tmp_path):
    r = _sample_report()
    r.markdown = "# hello"
    path = r.write(tmp_path / "out" / "r.md")
    assert path.exists()
    assert path.read_text() == "# hello"
