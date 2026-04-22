"""Brief tests."""
from __future__ import annotations

from researcher_assistant.brief import ResearchBrief, default_brief, parse_brief_json


def test_default_brief_has_expected_fields():
    b = default_brief("agentic AI", max_subtopics=3)
    assert b.topic == "agentic AI"
    assert len(b.subtopics) == 3
    assert b.angle
    assert len(b.guiding_questions) >= 3


def test_to_prompt_contains_sections():
    b = default_brief("RAG", max_subtopics=2)
    prompt = b.to_prompt()
    assert "Research topic: RAG" in prompt
    assert "Subtopics:" in prompt
    assert "Guiding questions:" in prompt


def test_parse_brief_json_clean():
    json_text = """
    {
      "angle": "A pragmatic look at the topic.",
      "subtopics": ["A", "B", "C"],
      "guiding_questions": ["Q1?", "Q2?"]
    }
    """
    b = parse_brief_json(json_text, "test topic")
    assert b.topic == "test topic"
    assert b.angle.startswith("A pragmatic")
    assert b.subtopics == ["A", "B", "C"]
    assert b.guiding_questions == ["Q1?", "Q2?"]


def test_parse_brief_json_with_code_fences():
    json_text = '```json\n{"angle": "x", "subtopics": [], "guiding_questions": []}\n```'
    b = parse_brief_json(json_text, "t")
    assert b.angle == "x"


def test_parse_brief_json_invalid_falls_back():
    b = parse_brief_json("not JSON at all", "my topic")
    assert b.topic == "my topic"
    assert b.subtopics  # default brief is used


def test_to_json_round_trip():
    b = ResearchBrief(
        topic="x", angle="y", subtopics=["a"], guiding_questions=["?"]
    )
    data = b.to_json()
    assert '"angle": "y"' in data
    assert '"subtopics"' in data
