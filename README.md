# FabMind

[![CI](https://github.com/ashrafghulam/fabmind/actions/workflows/ci.yml/badge.svg)](https://github.com/ashrafghulam/fabmind/actions/workflows/ci.yml)

A semiconductor AI assistant that answers questions about public wafer-defect papers with cited sources, queries a synthetic defect table, and classifies wafer maps from the public WM-811K dataset.

> Status: early development (Sprint 1). Personal portfolio project. Not used in any real fab; all defect/lot records are synthetic.

## Quick start (developers)

Needs Python 3.11 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                 # create .venv and install dependencies
uv run ruff check .     # lint
uv run mypy app         # type check
uv run pytest           # tests
```

## Local models (Ollama)

FabMind runs fully offline with [Ollama](https://ollama.com). Model names come from `.env` (see `.env.example`); defaults are `qwen2.5:7b` (LLM) and `bge-m3` (embeddings).

```bash
scripts/setup_models.sh          # Linux/macOS: pull models + health check
scripts\setup_models.cmd         # Windows: installs Ollama if missing, pulls models, health check
uv run python -m app.health      # health check only (exit code 0 = healthy)
```

On a laptop with limited RAM, set `LLM_MODEL=qwen2.5:3b` in `.env` (the 7B model failed to load on my 8 GB-class laptop: "unable to allocate CPU buffer").

## Docs

- Requirements and plan: [docs/SRS.md](docs/SRS.md)
- Daily log: [docs/devlog.md](docs/devlog.md)
