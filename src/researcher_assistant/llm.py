"""LLM helpers used by the crew.

Thin adapters that normalize OpenAI and Anthropic behind a single `generate()`.
Returns None when provider unavailable so callers can fall back.
"""
from __future__ import annotations

import importlib.util
import logging
import os

from researcher_assistant.config import LLMConfig

log = logging.getLogger(__name__)


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def llm_available(config: LLMConfig) -> bool:
    if config.provider == "openai":
        return bool(os.getenv("OPENAI_API_KEY")) and _has_module("openai")
    if config.provider == "anthropic":
        return bool(os.getenv("ANTHROPIC_API_KEY")) and _has_module("anthropic")
    return False


def generate(prompt: str, *, system: str | None, config: LLMConfig) -> str | None:
    """One-shot text generation. Returns None on any failure."""
    try:
        if config.provider == "openai":
            return _gen_openai(prompt, system, config)
        if config.provider == "anthropic":
            return _gen_anthropic(prompt, system, config)
    except Exception as e:  # noqa: BLE001
        log.warning("LLM generation failed, falling back: %s", e)
    return None


def _gen_openai(prompt: str, system: str | None, config: LLMConfig) -> str:
    from openai import OpenAI  # type: ignore

    client = OpenAI()
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    resp = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )
    return (resp.choices[0].message.content or "").strip()


def _gen_anthropic(prompt: str, system: str | None, config: LLMConfig) -> str:
    from anthropic import Anthropic  # type: ignore

    client = Anthropic()
    resp = client.messages.create(
        model=config.model,
        max_tokens=config.max_tokens,
        temperature=config.temperature,
        system=system or "You are a helpful research assistant.",
        messages=[{"role": "user", "content": prompt}],
    )
    if not resp.content:
        return ""
    block = resp.content[0]
    return (getattr(block, "text", "") or "").strip()
