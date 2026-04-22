"""CLI tests."""
from __future__ import annotations

from unittest.mock import patch

from click.testing import CliRunner

from researcher_assistant.cli import main
from researcher_assistant.tools.search import SearchResult


def test_cli_help():
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "research" in result.output.lower()


def test_cli_version():
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0


def test_cli_validate_default(configs_dir):
    runner = CliRunner()
    result = runner.invoke(main, ["validate", "-c", str(configs_dir / "default.yaml")])
    assert result.exit_code == 0
    assert "valid" in result.output.lower()


def test_cli_validate_missing_file():
    runner = CliRunner()
    result = runner.invoke(main, ["validate", "-c", "/no/such.yaml"])
    assert result.exit_code != 0


def test_cli_research_dry_run(configs_dir, tmp_path):
    runner = CliRunner()
    out = tmp_path / "report.md"
    stub = [
        SearchResult(
            title="Stub", url="https://example.com/a", snippet="some text."
        )
    ]
    with patch(
        "researcher_assistant.crew.SearchTool.run", return_value=stub
    ):
        result = runner.invoke(
            main,
            [
                "research",
                "test topic",
                "-c",
                str(configs_dir / "minimal.yaml"),
                "-o",
                str(out),
                "--dry-run",
            ],
        )
    assert result.exit_code == 0, result.output
    assert out.exists()
    assert "Research Report: test topic" in out.read_text()
