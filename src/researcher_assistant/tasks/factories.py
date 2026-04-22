"""CrewAI Task factories — task descriptions tailored to each agent."""
from __future__ import annotations

from typing import Any


def _require_crewai() -> Any:
    try:
        import crewai  # type: ignore

        return crewai
    except ImportError as e:  # pragma: no cover
        raise ImportError("CrewAI is required to build tasks") from e


def build_plan_task(topic: str, *, agent: Any, max_subtopics: int = 4) -> Any:
    crewai = _require_crewai()
    description = (
        f"Research topic: {topic}\n\n"
        "Produce a research brief with:\n"
        "  - one clear angle (single sentence)\n"
        f"  - exactly {max_subtopics} focused subtopics\n"
        "  - 3-5 guiding questions a thoughtful reader would want answered\n\n"
        "Return your output as strict JSON with keys: "
        '{"angle": str, "subtopics": [str], "guiding_questions": [str]}. '
        "Do not include any prose before or after the JSON."
    )
    return crewai.Task(
        description=description,
        expected_output="A JSON object with angle, subtopics, and guiding_questions.",
        agent=agent,
    )


def build_research_task(brief_text: str, *, agent: Any, context: list | None = None) -> Any:
    crewai = _require_crewai()
    description = (
        "Using the research brief below, investigate each subtopic.\n"
        "For each subtopic, run ONE web search, then fetch the top 2-3 pages.\n"
        "Record concise evidence snippets (<= 3 sentences each) with their source URLs.\n\n"
        f"BRIEF:\n{brief_text}\n\n"
        "Return strict JSON: "
        '{"evidence": [{"subtopic": str, "snippet": str, "url": str, "title": str}]}.'
    )
    return crewai.Task(
        description=description,
        expected_output="JSON object with a list of evidence items, each carrying a URL.",
        agent=agent,
        context=context or [],
    )


def build_write_task(*, agent: Any, context: list | None = None) -> Any:
    crewai = _require_crewai()
    description = (
        "Using the research brief and the evidence from previous tasks, write a "
        "Markdown report with this exact structure:\n"
        "  # <Title>\n"
        "  ## Executive summary\n"
        "  <2-4 sentence summary>\n"
        "  ## <one heading per subtopic>\n"
        "  <2-4 paragraphs; cite sources inline like [Source Title](url)>\n"
        "  ## Sources\n"
        "  <bulleted list of unique sources>\n\n"
        "Return the Markdown only — no preamble, no JSON."
    )
    return crewai.Task(
        description=description,
        expected_output="A complete Markdown research report.",
        agent=agent,
        context=context or [],
    )
