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

## Docs

- Requirements and plan: [docs/SRS.md](docs/SRS.md)
- Daily log: [docs/devlog.md](docs/devlog.md)
