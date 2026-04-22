# Researcher Assistant Agent 🔬

**A multi-agent research system built with [CrewAI](https://docs.crewai.com/)** — inspired by Analytics Vidhya's "Top 5 Agentic AI Projects" (Project #4).

This is an intermediate-level, production-ready reference implementation that demonstrates the core building blocks of collaborative AI systems: **agents, tools, and task orchestration**. It also ships with a lightweight, dependency-free **fallback mode** so you can run the pipeline end-to-end **without any API keys or CrewAI installed**.

---

## ✨ Features

- **Multi-agent collaboration** — a *Planner*, a *Researcher*, and a *Writer* work as a crew, each with its own role, goal, and tools.
- **CrewAI-native** — built on CrewAI's `Agent` / `Task` / `Crew` primitives with lazy imports.
- **Graceful fallback** — when CrewAI or API keys aren't available, a deterministic `FallbackCrew` runs the same pipeline so demos and tests work offline.
- **Real research tools** — DuckDuckGo web search + lightweight web-page scraping. Pluggable `Tool` interface for adding your own.
- **Structured outputs** — research briefs, source-grounded evidence, and final Markdown reports rendered via Jinja2.
- **CLI + library usage** — `researcher-assistant research "your topic"` or import `ResearchCrew` directly.
- **Tested & CI-ready** — full pytest suite, GitHub Actions workflow, ruff + mypy configured.

---

## 🚀 Quickstart

```bash
pip install -e ".[all,dev]"

# Offline demo — no API keys, no CrewAI needed
researcher-assistant research "agentic AI systems in 2026" --dry-run -o report.md

# Live mode — CrewAI + an LLM
export OPENAI_API_KEY="..."     # or ANTHROPIC_API_KEY
researcher-assistant research "agentic AI systems in 2026" -o report.md
```

---

## 🧠 How it works

```
                    ┌─────────────────────────────┐
  User topic ──►    │  Planner Agent              │
                    │  → research brief           │
                    │    (angle, subtopics, qs)   │
                    └────────────┬────────────────┘
                                 ▼
                    ┌─────────────────────────────┐
                    │  Researcher Agent           │
                    │  → uses search + scrape     │
                    │    tools, collects evidence │
                    └────────────┬────────────────┘
                                 ▼
                    ┌─────────────────────────────┐
                    │  Writer Agent               │
                    │  → synthesizes sourced      │
                    │    Markdown report          │
                    └────────────┬────────────────┘
                                 ▼
                         Final report.md
```

1. **Plan** — the Planner turns the topic into a research brief: 3–5 focused subtopics, guiding questions, and a stated angle.
2. **Research** — the Researcher runs one search per subtopic, scrapes top results, and produces evidence snippets with source URLs.
3. **Write** — the Writer takes the brief + evidence and produces a structured Markdown report with inline citations.

Each step is a **CrewAI Task** bound to an **Agent** with specific tools. When CrewAI isn't installed (or `--dry-run` is used), the `FallbackCrew` runs the same pipeline using direct tool calls and templated writing.

---

## 📁 Project layout

```
researcher-assistant/
├── src/researcher_assistant/
│   ├── __init__.py
│   ├── cli.py                  # `researcher-assistant` entry point
│   ├── config.py               # Pydantic config models + YAML loader
│   ├── crew.py                 # CrewAI crew builder + FallbackCrew
│   ├── brief.py                # Research brief data model
│   ├── report.py               # Report data model & renderer
│   ├── llm.py                  # LLM selection helper (OpenAI / Anthropic)
│   ├── agents/                 # Agent factories (planner/researcher/writer)
│   ├── tasks/                  # CrewAI task factories
│   ├── tools/                  # search + scrape tools
│   └── templates/              # Jinja2 report template
├── tests/                      # pytest suite
├── configs/default.yaml        # sample config
├── .github/workflows/ci.yml
└── pyproject.toml
```

---

## ⚙️ Configuration

```yaml
research:
  max_subtopics: 4
  results_per_subtopic: 5
  scrape_top_n: 3
  language: "en"
  max_snippet_chars: 800

llm:
  provider: "openai"            # openai | anthropic | fallback
  model: "gpt-4o-mini"          # or claude-sonnet-4-5
  temperature: 0.3
  max_tokens: 1024

output:
  format: "markdown"
  template: "default"
  include_sources: true
```

---

## 🧩 Library usage

```python
from researcher_assistant import ResearchCrew, load_config

config = load_config("configs/default.yaml")
crew = ResearchCrew(config, dry_run=True)
report = crew.run("multi-agent orchestration patterns")

print(report.title)
print(report.markdown)
```

---

## 🧪 Testing

```bash
pytest                 # full suite
pytest --cov           # with coverage
ruff check .           # lint
```

All tests use stubbed tools and the `FallbackCrew` — no API keys required.

---

## 🔌 Extending

**Add a new tool:** subclass `Tool` in `tools/base.py` and register it in `crew.py`.

**Swap the LLM:** edit `llm.py` — supports OpenAI and Anthropic out of the box.

**Customize the report:** drop a Jinja2 template into `src/researcher_assistant/templates/` and reference it in the config.

---

## 📝 License

MIT. See `LICENSE`.

## 🙏 Acknowledgments

Inspired by Analytics Vidhya's "Top 5 Agentic AI Projects" — Project #4: *Building a Researcher Assistant Agent with CrewAI*.
