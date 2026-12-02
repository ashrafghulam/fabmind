#!/usr/bin/env bash
# Download open-access demo papers (if needed) and ingest them into Chroma.
set -euo pipefail
uv run python scripts/download_papers.py --max 25
uv run python -m app.rag.ingest
echo "Second run (should skip every file):"
uv run python -m app.rag.ingest
