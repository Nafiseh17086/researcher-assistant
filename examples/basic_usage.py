"""Minimal library-usage example. Runs in dry-run mode — no API keys needed."""
from __future__ import annotations

from pathlib import Path

from researcher_assistant import ResearchCrew, load_config


def main() -> None:
    cfg = load_config(Path(__file__).parent.parent / "configs" / "default.yaml")
    crew = ResearchCrew(cfg, dry_run=True)
    print(f"Using runner: {crew.runner_name}")

    report = crew.run("retrieval augmented generation")
    print(f"\nReport has {len(report.sections)} section(s):")
    for s in report.sections:
        print(f"  - {s.heading} ({len(s.sources)} sources)")

    out = Path("report.preview.md")
    out.write_text(report.markdown, encoding="utf-8")
    print(f"\nWrote preview to: {out}")


if __name__ == "__main__":
    main()
