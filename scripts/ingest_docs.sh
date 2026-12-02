#!/usr/bin/env bash
# Download open-access demo papers (if needed) and ingest them into Chroma.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"          # where the uv installer puts uv
export UV_PROJECT_ENVIRONMENT="${UV_PROJECT_ENVIRONMENT:-.venv-wsl}"  # keep the Linux venv separate under WSL
uv run python scripts/download_papers.py --max 25
uv run python -m app.rag.ingest
echo "Second run (should skip every file):"
uv run python -m app.rag.ingest
