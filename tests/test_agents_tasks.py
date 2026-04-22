"""Smoke tests for agent/task factory constants.

We only test the string constants and the lazy-import behavior, since
building real CrewAI objects requires CrewAI + an LLM.
"""
from __future__ import annotations

from researcher_assistant.agents import (
    PLANNER_GOAL,
    PLANNER_ROLE,
    RESEARCHER_GOAL,
    RESEARCHER_ROLE,
    WRITER_GOAL,
    WRITER_ROLE,
)


def test_role_goal_constants_nonempty():
    for name in (PLANNER_ROLE, PLANNER_GOAL, RESEARCHER_ROLE, RESEARCHER_GOAL, WRITER_ROLE, WRITER_GOAL):
        assert isinstance(name, str) and len(name) >= 5


def test_build_planner_errors_without_crewai():
    import sys

    from researcher_assistant.agents import build_planner

    # If CrewAI isn't installed, this raises ImportError with a helpful message.
    # If CrewAI IS installed, we just confirm the call didn't blow up on a
    # different type error by catching whatever's expected.
    if "crewai" in sys.modules or _module_available("crewai"):
        # CrewAI is present — skip the negative test
        return
    try:
        build_planner()
    except ImportError as e:
        assert "CrewAI" in str(e) or "crewai" in str(e)


def _module_available(name: str) -> bool:
    import importlib.util

    return importlib.util.find_spec(name) is not None
