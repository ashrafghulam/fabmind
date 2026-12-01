@echo off
REM Set up FabMind's local models on Windows: install Ollama (if missing),
REM pull the LLM and embedding models, then run the health check.
REM Double-click this file, or run it from the project folder.
cd /d "%~dp0.."

set LLM_MODEL=qwen2.5:7b
set EMBED_MODEL=bge-m3

where ollama >nul 2>nul
if errorlevel 1 (
    echo Installing Ollama with winget...
    winget install --id Ollama.Ollama -e --accept-source-agreements --accept-package-agreements
    set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama"
)

REM Make sure the Ollama server is running (harmless if it already is)
start "" /b ollama serve >nul 2>nul
timeout /t 5 /nobreak >nul

echo Pulling %LLM_MODEL% (about 4.7 GB)...
ollama pull %LLM_MODEL%
echo Pulling %EMBED_MODEL% (about 1.2 GB)...
ollama pull %EMBED_MODEL%

echo Running health check...
uv run python -m app.health > scripts\health_result.txt 2>&1
type scripts\health_result.txt
echo.
echo Done. You can close this window.
pause
