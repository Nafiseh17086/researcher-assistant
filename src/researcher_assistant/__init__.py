"""Researcher Assistant — multi-agent research system built with CrewAI."""
from researcher_assistant.brief import ResearchBrief
from researcher_assistant.config import Config, load_config
from researcher_assistant.crew import ResearchCrew
from researcher_assistant.report import Report, ReportSection, Source

__version__ = "0.1.0"
__all__ = [
    "ResearchCrew",
    "ResearchBrief",
    "Report",
    "ReportSection",
    "Source",
    "Config",
    "load_config",
]
