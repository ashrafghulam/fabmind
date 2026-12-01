#!/usr/bin/env bash
# Pull the models FabMind needs (Linux/macOS). Windows: scripts\setup_models.cmd
# Model names come from .env if present, otherwise the defaults below.
set -euo pipefail

if [ -f .env ]; then set -a; . ./.env; set +a; fi
LLM_MODEL="${LLM_MODEL:-qwen2.5:7b}"
EMBED_MODEL="${EMBED_MODEL:-bge-m3}"

command -v ollama >/dev/null || { echo "Ollama not installed: https://ollama.com/download"; exit 1; }
ollama pull "$LLM_MODEL"
ollama pull "$EMBED_MODEL"
uv run python -m app.health
