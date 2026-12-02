@echo off
REM Windows helper: download demo papers (if needed) and ingest them into Chroma.
REM Ollama must be running with the embedding model (scripts\setup_models.cmd).
cd /d "%~dp0.."

echo Downloading open-access demo papers from arXiv...
uv run python scripts\download_papers.py --max 25

echo.
echo First ingestion run...
uv run python -m app.rag.ingest > scripts\ingest_result.txt 2>&1
echo Second run (should skip every file)... >> scripts\ingest_result.txt
uv run python -m app.rag.ingest >> scripts\ingest_result.txt 2>&1
type scripts\ingest_result.txt
echo.
echo Done. You can close this window.
pause
