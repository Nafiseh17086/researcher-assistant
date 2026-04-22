"""Config loading tests."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from researcher_assistant.config import Config, load_config


def test_load_default_yaml(configs_dir):
    cfg = load_config(configs_dir / "default.yaml")
    assert isinstance(cfg, Config)
    assert cfg.research.max_subtopics == 4


def test_load_minimal_yaml(configs_dir):
    cfg = load_config(configs_dir / "minimal.yaml")
    assert cfg.llm.provider == "fallback"
    assert cfg.research.max_subtopics == 2


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_config("/no/such/file.yaml")


def test_defaults():
    cfg = Config()
    assert cfg.research.max_subtopics == 4
    assert cfg.llm.provider == "openai"
    assert cfg.output.format == "markdown"


def test_bad_provider_rejected():
    with pytest.raises(ValidationError):
        Config.model_validate({"llm": {"provider": "bogus"}})
