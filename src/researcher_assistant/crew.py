"""Crew orchestrator.

Two implementations:

- `CrewAIRunner`  — uses real CrewAI Agents + Tasks with an LLM. Lazy-imports
  CrewAI so the package works without it.
- `FallbackRunner` — deterministic offline pipeline. Runs the same logical
  steps (plan → research → write) using direct tool calls and templated
  writing. Used for --dry-run, tests, and when CrewAI / API keys aren't
  available.

`ResearchCrew` is the user-facing wrapper that auto-selects a runner.
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from researcher_assistant.brief import ResearchBrief, default_brief, parse_brief_json
from researcher_assistant.config import Config
from researcher_assistant.llm import generate, llm_available
from researcher_assistant.report import (
    Report,
    ReportSection,
    Source,
    dedupe_sources,
    render_report,
)
from researcher_assistant.tools import ScrapeTool, SearchTool

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Runner interface
# ---------------------------------------------------------------------------


class Runner(ABC):
    """A concrete pipeline implementation."""

    @abstractmethod
    def run(self, topic: str) -> Report:
        ...


# ---------------------------------------------------------------------------
# Fallback (offline) runner
# ---------------------------------------------------------------------------


class FallbackRunner(Runner):
    """Deterministic, dependency-light pipeline.

    - Plan: default_brief() — template-based.
    - Research: SearchTool + ScrapeTool (both gracefully degrade offline).
    - Write: Jinja2 template + simple text assembly. If an LLM is actually
      available, we still use it per-section for nicer prose; if not, we
      produce a clean templated summary.
    """

    def __init__(
        self,
        config: Config,
        *,
        search: SearchTool | None = None,
        scrape: ScrapeTool | None = None,
        force_no_llm: bool = False,
    ) -> None:
        self.config = config
        self.search = search or SearchTool(
            max_results=config.research.results_per_subtopic,
            language=config.research.language,
        )
        self.scrape = scrape or ScrapeTool(
            max_chars=max(config.research.max_snippet_chars * 4, 2000)
        )
        self.force_no_llm = force_no_llm

    # ---- steps --------------------------------------------------------

    def plan(self, topic: str) -> ResearchBrief:
        if not self.force_no_llm and llm_available(self.config.llm):
            system = (
                "You are a seasoned research editor. Produce strictly valid JSON "
                "with keys 'angle' (string), 'subtopics' (array of strings), and "
                "'guiding_questions' (array of strings). No prose outside JSON."
            )
            prompt = (
                f"Topic: {topic}\n"
                f"Produce exactly {self.config.research.max_subtopics} focused "
                "subtopics and 3-5 guiding questions. Return JSON only."
            )
            text = generate(prompt, system=system, config=self.config.llm)
            if text:
                return parse_brief_json(text, topic)
        return default_brief(topic, max_subtopics=self.config.research.max_subtopics)

    def research(self, brief: ResearchBrief) -> dict[str, list[Source]]:
        """One search per subtopic, scrape top-N. Returns sources per subtopic."""
        evidence: dict[str, list[Source]] = {}
        scrape_n = self.config.research.scrape_top_n
        max_chars = self.config.research.max_snippet_chars

        for sub in brief.subtopics:
            query = f"{brief.topic} — {sub}"
            results = self.search.run(query)
            sources: list[Source] = []
            for i, r in enumerate(results):
                snippet = r.snippet or ""
                # Scrape the top N for richer snippets
                if i < scrape_n:
                    scraped = self.scrape.run(r.url)
                    if scraped.ok and scraped.text:
                        snippet = (scraped.text[:max_chars]).strip() or snippet
                sources.append(
                    Source(
                        title=r.title or r.url,
                        url=r.url,
                        snippet=snippet[:max_chars].strip(),
                    )
                )
            evidence[sub] = sources
        return evidence

    def write(
        self, brief: ResearchBrief, evidence: dict[str, list[Source]]
    ) -> Report:
        # Compose sections. Use an LLM if available for the per-section prose,
        # otherwise produce a clean templated summary of the evidence.
        use_llm = not self.force_no_llm and llm_available(self.config.llm)

        sections: list[ReportSection] = []
        for sub in brief.subtopics:
            sources = evidence.get(sub, [])
            body = self._write_section_body(brief, sub, sources, use_llm=use_llm)
            sections.append(
                ReportSection(heading=sub, body=body, sources=sources)
            )

        # Executive summary
        summary = self._write_summary(brief, sections, use_llm=use_llm)

        all_sources = dedupe_sources(
            [s for sec in sections for s in sec.sources]
        )
        report = Report(
            topic=brief.topic,
            title=f"Research Report: {brief.topic}",
            summary=summary,
            sections=sections,
            all_sources=all_sources,
        )
        report.markdown = render_report(
            report,
            template=self.config.output.template,
            include_sources=self.config.output.include_sources,
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        )
        return report

    # ---- helpers ------------------------------------------------------

    def _write_section_body(
        self,
        brief: ResearchBrief,
        subtopic: str,
        sources: list[Source],
        *,
        use_llm: bool,
    ) -> str:
        if not sources:
            return "*No evidence collected for this subtopic.*"

        if use_llm:
            system = (
                "You are a technical writer. Write 2-3 short paragraphs grounded "
                "in the evidence provided. Cite sources inline using Markdown "
                "link syntax [Title](url). Do not invent facts or links."
            )
            evidence_block = "\n".join(
                f"- [{s.title}]({s.url}): {s.snippet}" for s in sources[:6]
            )
            prompt = (
                f"Topic: {brief.topic}\n"
                f"Subtopic: {subtopic}\n\n"
                f"Evidence:\n{evidence_block}\n\n"
                "Write the section now (Markdown, no heading, no section title)."
            )
            text = generate(prompt, system=system, config=self.config.llm)
            if text:
                return text.strip()

        # Templated fallback
        lines = [
            f"The following points emerged on **{subtopic}**:",
            "",
        ]
        for s in sources[:4]:
            bullet = s.snippet.split(". ")[0].strip()
            if bullet and not bullet.endswith("."):
                bullet += "."
            if bullet:
                lines.append(f"- {bullet} [source]({s.url})")
        return "\n".join(lines)

    def _write_summary(
        self,
        brief: ResearchBrief,
        sections: list[ReportSection],
        *,
        use_llm: bool,
    ) -> str:
        if use_llm:
            section_blurbs = "\n".join(
                f"- {s.heading}: {s.body[:200].strip()}…" for s in sections
            )
            prompt = (
                f"Topic: {brief.topic}\n"
                f"Angle: {brief.angle}\n\n"
                f"Section summaries:\n{section_blurbs}\n\n"
                "Write a 2-4 sentence executive summary. Plain prose, no bullets."
            )
            text = generate(
                prompt,
                system="You are a technical writer. Be concise and concrete.",
                config=self.config.llm,
            )
            if text:
                return text.strip()

        return (
            f"This report covers {brief.topic} across "
            f"{len(sections)} subtopic(s): "
            f"{', '.join(s.heading for s in sections)}. "
            f"{brief.angle or 'It summarizes the main themes with sourced evidence.'}"
        )

    # ---- top-level ----------------------------------------------------

    def run(self, topic: str) -> Report:
        log.info("Planning…")
        brief = self.plan(topic)
        log.info("Researching %d subtopic(s)…", len(brief.subtopics))
        evidence = self.research(brief)
        log.info("Writing report…")
        return self.write(brief, evidence)


# ---------------------------------------------------------------------------
# CrewAI runner
# ---------------------------------------------------------------------------


class CrewAIRunner(Runner):
    """Real CrewAI Agents + Tasks. Requires crewai + a configured LLM provider.

    If CrewAI's output is unparseable, we defensively fall through to the
    FallbackRunner so the user still gets a report.
    """

    def __init__(self, config: Config) -> None:
        self.config = config
        self._fallback = FallbackRunner(config)

    def run(self, topic: str) -> Report:
        try:
            import crewai  # type: ignore  # noqa: F401
        except ImportError:
            log.warning("CrewAI not installed — using FallbackRunner.")
            return self._fallback.run(topic)

        # For this reference implementation, we run CrewAI's planning agent
        # then hand back to the deterministic research+write pipeline (which
        # itself uses the LLM per-section). This gives us the benefit of
        # CrewAI's agent framing for the upfront brief while keeping the
        # research/scrape step reliable.
        try:
            from researcher_assistant.agents import build_planner
            from researcher_assistant.tasks import build_plan_task

            planner = build_planner(verbose=False)
            plan_task = build_plan_task(
                topic, agent=planner, max_subtopics=self.config.research.max_subtopics
            )
            crew = crewai.Crew(  # type: ignore[attr-defined]
                agents=[planner], tasks=[plan_task], verbose=False
            )
            raw = crew.kickoff()
            brief = parse_brief_json(str(raw), topic)
            evidence = self._fallback.research(brief)
            return self._fallback.write(brief, evidence)
        except Exception as e:  # noqa: BLE001
            log.warning("CrewAI path failed (%s) — using fallback", e)
            return self._fallback.run(topic)


# ---------------------------------------------------------------------------
# User-facing wrapper
# ---------------------------------------------------------------------------


class ResearchCrew:
    """Selects between CrewAIRunner and FallbackRunner based on availability.

    - If `dry_run=True`, always uses FallbackRunner with LLM disabled.
    - Else if CrewAI + LLM are both available, uses CrewAIRunner.
    - Else uses FallbackRunner (which may still use an LLM if one is set up).
    """

    def __init__(self, config: Config, *, dry_run: bool = False) -> None:
        self.config = config
        self.dry_run = dry_run
        self._runner = self._select_runner()

    def _select_runner(self) -> Runner:
        if self.dry_run:
            return FallbackRunner(self.config, force_no_llm=True)

        try:
            import crewai  # type: ignore  # noqa: F401

            if llm_available(self.config.llm):
                return CrewAIRunner(self.config)
        except ImportError:
            pass
        return FallbackRunner(self.config)

    def run(self, topic: str) -> Report:
        return self._runner.run(topic)

    @property
    def runner_name(self) -> str:
        return self._runner.__class__.__name__
