"""Configuration models and YAML loader."""
from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field


class ResearchConfig(BaseModel):
    max_subtopics: int = Field(4, ge=1, le=10)
    results_per_subtopic: int = Field(5, ge=1, le=20)
    scrape_top_n: int = Field(3, ge=0, le=10)
    language: str = "en"
    max_snippet_chars: int = Field(800, ge=100, le=5000)


class LLMConfig(BaseModel):
    provider: Literal["openai", "anthropic", "fallback"] = "openai"
    model: str = "gpt-4o-mini"
    temperature: float = Field(0.3, ge=0.0, le=2.0)
    max_tokens: int = Field(1024, ge=64, le=8192)


class OutputConfig(BaseModel):
    format: Literal["markdown"] = "markdown"
    template: str = "default"
    include_sources: bool = True


class Config(BaseModel):
    research: ResearchConfig = Field(default_factory=ResearchConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)


def load_config(path: str | Path) -> Config:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Config file not found: {p}")
    with p.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return Config.model_validate(raw)
