"""Command-line interface for researcher-assistant."""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.logging import RichHandler

from researcher_assistant import __version__
from researcher_assistant.config import Config, load_config
from researcher_assistant.crew import ResearchCrew

console = Console()


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True, show_path=False)],
    )


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="researcher-assistant")
def main() -> None:
    """Multi-agent research assistant built with CrewAI."""


@main.command()
@click.argument("topic")
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Path to YAML config file. Defaults to configs/default.yaml if present.",
)
@click.option(
    "--out",
    "-o",
    default="report.md",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Output file path.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Run offline: no LLM or CrewAI calls. Uses deterministic fallback.",
)
@click.option("-v", "--verbose", is_flag=True, help="Verbose logging.")
def research(topic: str, config: Path | None, out: Path, dry_run: bool, verbose: bool) -> None:
    """Run the full research pipeline on TOPIC and write a report."""
    _setup_logging(verbose)

    if config:
        cfg = load_config(config)
    else:
        default_path = Path("configs/default.yaml")
        cfg = load_config(default_path) if default_path.exists() else Config()

    console.print(f"[bold cyan]Topic:[/] {topic}")
    if dry_run:
        console.print("[yellow]⚠ dry-run mode — no LLM calls[/]")

    crew = ResearchCrew(cfg, dry_run=dry_run)
    console.print(f"[bold cyan]Runner:[/] {crew.runner_name}")
    report = crew.run(topic)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report.markdown, encoding="utf-8")

    console.print(
        f"[bold green]✓ Wrote[/] {out} "
        f"({len(report.sections)} section(s), {len(report.all_sources)} unique source(s))"
    )


@main.command()
@click.option(
    "--config",
    "-c",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
def validate(config: Path) -> None:
    """Validate a config file without running the pipeline."""
    try:
        cfg = load_config(config)
    except Exception as e:
        console.print(f"[bold red]✗ Invalid:[/] {e}")
        sys.exit(1)
    console.print("[bold green]✓ Config valid.[/]")
    console.print(f"  LLM provider: {cfg.llm.provider} ({cfg.llm.model})")
    console.print(f"  Max subtopics: {cfg.research.max_subtopics}")
    console.print(f"  Output format: {cfg.output.format}")


if __name__ == "__main__":  # pragma: no cover
    main()
