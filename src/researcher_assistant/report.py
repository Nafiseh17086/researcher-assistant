"""Report data model and Jinja2 renderer."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import ChoiceLoader, Environment, FileSystemLoader, PackageLoader, select_autoescape


@dataclass
class Source:
    title: str
    url: str
    snippet: str = ""

    def dedupe_key(self) -> str:
        return self.url.strip().lower()


@dataclass
class ReportSection:
    heading: str
    body: str
    sources: list[Source] = field(default_factory=list)


@dataclass
class Report:
    topic: str
    title: str
    summary: str
    sections: list[ReportSection] = field(default_factory=list)
    all_sources: list[Source] = field(default_factory=list)
    markdown: str = ""

    def write(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.markdown, encoding="utf-8")
        return p


def _make_env(extra_dirs: list[str | Path] | None = None) -> Environment:
    loaders = [PackageLoader("researcher_assistant", "templates")]
    if extra_dirs:
        loaders.insert(0, FileSystemLoader([str(d) for d in extra_dirs]))
    return Environment(
        loader=ChoiceLoader(loaders),
        autoescape=select_autoescape(enabled_extensions=("html",)),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_report(
    report: Report,
    *,
    template: str = "default",
    include_sources: bool = True,
    generated_at: str = "",
) -> str:
    env = _make_env()
    name = "report" if template == "default" else template
    tmpl = env.get_template(f"{name}.md.j2")
    return tmpl.render(
        report=report,
        include_sources=include_sources,
        generated_at=generated_at,
    )


def dedupe_sources(sources: list[Source]) -> list[Source]:
    seen: set[str] = set()
    out: list[Source] = []
    for s in sources:
        key = s.dedupe_key()
        if key and key not in seen:
            seen.add(key)
            out.append(s)
    return out
