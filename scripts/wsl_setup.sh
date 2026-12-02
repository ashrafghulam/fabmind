#!/usr/bin/env bash
# One-time setup inside WSL (Ubuntu) for working on the Windows project folder.
# Run from the project folder:  bash scripts/wsl_setup.sh
set -euo pipefail

# 1. uv (Python package manager) for Linux
if ! command -v uv >/dev/null; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$PATH"

# 2. Keep the Linux virtual environment separate from the Windows one (.venv)
if ! grep -q UV_PROJECT_ENVIRONMENT ~/.bashrc; then
  echo 'export UV_PROJECT_ENVIRONMENT=.venv-wsl' >> ~/.bashrc
fi
export UV_PROJECT_ENVIRONMENT=.venv-wsl

# 3. Install Python 3.11 + project packages, then run the tests
uv sync
uv run pytest -q

# 4. Check that Ollama on Windows is reachable from WSL
uv run python -m app.health || echo "Ollama not reachable: check networkingMode=mirrored in .wslconfig and that Ollama runs on Windows."
