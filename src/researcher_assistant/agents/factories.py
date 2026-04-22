"""CrewAI Agent factories — role/goal/backstory + optional tools.

CrewAI is imported lazily so the package works without it installed
(the FallbackCrew runs the same flow without CrewAI).
"""
from __future__ import annotations

from typing import Any

PLANNER_ROLE = "Research Planner"
PLANNER_GOAL = (
    "Turn a broad research topic into a focused research brief: a clear angle, "
    "3-5 subtopics, and 3-5 guiding questions a smart reader would want answered."
)
PLANNER_BACKSTORY = (
    "You are a seasoned research editor who has briefed dozens of writers. "
    "You know how to scope a topic so investigation stays focused and useful."
)

RESEARCHER_ROLE = "Researcher"
RESEARCHER_GOAL = (
    "For each subtopic in the brief, use search and page-fetch tools to gather "
    "concise, sourced evidence. Prefer recent, reputable sources."
)
RESEARCHER_BACKSTORY = (
    "You are a relentless fact-finder who treats every claim as testable. "
    "You always record the URL alongside any piece of evidence you use."
)

WRITER_ROLE = "Report Writer"
WRITER_GOAL = (
    "Synthesize the brief and evidence into a clear, well-structured Markdown "
    "report with a short executive summary, one section per subtopic, and "
    "inline citations."
)
WRITER_BACKSTORY = (
    "You are a technical writer known for lucid, tightly-scoped articles. "
    "You avoid filler, hedge appropriately, and always back claims with sources."
)


def _require_crewai() -> Any:
    try:
        import crewai  # type: ignore

        return crewai
    except ImportError as e:  # pragma: no cover
        raise ImportError(
            "CrewAI is not installed. Install with `pip install crewai crewai-tools` "
            "or run with dry_run=True to use the fallback pipeline."
        ) from e


def build_planner(*, llm: Any = None, verbose: bool = False) -> Any:
    crewai = _require_crewai()
    return crewai.Agent(
        role=PLANNER_ROLE,
        goal=PLANNER_GOAL,
        backstory=PLANNER_BACKSTORY,
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
    )


def build_researcher(
    *, llm: Any = None, tools: list | None = None, verbose: bool = False
) -> Any:
    crewai = _require_crewai()
    return crewai.Agent(
        role=RESEARCHER_ROLE,
        goal=RESEARCHER_GOAL,
        backstory=RESEARCHER_BACKSTORY,
        llm=llm,
        tools=tools or [],
        verbose=verbose,
        allow_delegation=False,
    )


def build_writer(*, llm: Any = None, verbose: bool = False) -> Any:
    crewai = _require_crewai()
    return crewai.Agent(
        role=WRITER_ROLE,
        goal=WRITER_GOAL,
        backstory=WRITER_BACKSTORY,
        llm=llm,
        verbose=verbose,
        allow_delegation=False,
    )
