"""Research brief — the Planner's output, feeds the Researcher."""
from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass
class ResearchBrief:
    topic: str
    angle: str = ""
    subtopics: list[str] = field(default_factory=list)
    guiding_questions: list[str] = field(default_factory=list)

    def to_prompt(self) -> str:
        lines = [f"Research topic: {self.topic}"]
        if self.angle:
            lines.append(f"Angle: {self.angle}")
        if self.subtopics:
            lines.append("Subtopics:")
            lines.extend(f"  - {s}" for s in self.subtopics)
        if self.guiding_questions:
            lines.append("Guiding questions:")
            lines.extend(f"  - {q}" for q in self.guiding_questions)
        return "\n".join(lines)

    def to_json(self) -> str:
        return json.dumps(
            {
                "topic": self.topic,
                "angle": self.angle,
                "subtopics": self.subtopics,
                "guiding_questions": self.guiding_questions,
            },
            indent=2,
        )


def default_brief(topic: str, max_subtopics: int = 4) -> ResearchBrief:
    """Deterministic fallback brief — used when no LLM is available."""
    base = topic.strip()
    candidates = [
        f"Overview of {base}",
        f"Key techniques and approaches in {base}",
        f"Real-world applications of {base}",
        f"Challenges and limitations of {base}",
        f"Recent developments in {base}",
        f"Future outlook for {base}",
    ]
    words = [w for w in topic.split() if len(w) > 2]
    return ResearchBrief(
        topic=topic,
        angle=f"Balanced, sourced overview of {base} for a technical audience.",
        subtopics=candidates[:max_subtopics],
        guiding_questions=[
            f"What is {base}?",
            f"Why does {base} matter now?",
            f"What are the main tradeoffs when working with {base}?",
            f"What are the leading tools related to {' '.join(words[:3]) or base}?",
        ],
    )


def parse_brief_json(text: str, topic: str) -> ResearchBrief:
    """Parse LLM-produced JSON into a ResearchBrief, forgivingly."""
    # Strip code fences if present
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    cleaned = cleaned.strip()

    try:
        data = json.loads(cleaned)
    except Exception:
        return default_brief(topic)

    return ResearchBrief(
        topic=topic,
        angle=str(data.get("angle", "")),
        subtopics=[str(s) for s in data.get("subtopics", [])],
        guiding_questions=[str(q) for q in data.get("guiding_questions", [])],
    )
