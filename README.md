# FabMind

[![CI](https://github.com/ashrafghulam/fabmind/actions/workflows/ci.yml/badge.svg)](https://github.com/ashrafghulam/fabmind/actions/workflows/ci.yml)

An offline **agentic RAG system**: cited answers over any document collection, plain-language questions over any SQL database, multi-step planning with tools, conversation memory, an MCP server and measured evaluation. Runs on local models with Ollama.

**Demo domain:** semiconductor wafer defects (public papers, a synthetic defect table, and an optional wafer-map CNN tool trained on the public WM-811K dataset). A second demo domain is planned to show the core is general.

> Status: early development (Sprint 1). Personal learning and portfolio project. Not used in any real fab; all defect/lot records are synthetic.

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

## Documents (RAG index)

```bash
uv run python scripts/download_papers.py --max 25   # open-access demo papers from arXiv (kept local, not committed)
uv run python -m app.rag.ingest                      # chunk, embed (bge-m3) and store in Chroma; re-runs skip unchanged files
```

Any PDF, Markdown or text files in `data/docs/` work; see [data/docs/README.md](data/docs/README.md). Windows: `scripts\ingest_docs.cmd` does both steps.

## Docs

- Requirements and plan: [docs/SRS.md](docs/SRS.md)
- Daily log: [docs/devlog.md](docs/devlog.md)
- Problems met and their fixes: [docs/blockers.csv](docs/blockers.csv)
- Status report (Excel, built from GitHub, git and the docs above): `uv run python scripts/work_report.py` writes `docs/reports/FabMind_Status_Report.xlsx`. Hours come from [docs/timesheet.csv](docs/timesheet.csv) when given, otherwise they are estimated from commit times and marked "est.".
