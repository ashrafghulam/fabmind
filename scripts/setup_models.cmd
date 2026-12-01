@echo off
REM Set up FabMind's local models on Windows: install Ollama (if missing),
REM pull the LLM and embedding models, then run the health check.
REM Double-click this file, or run it from the project folder.
cd /d "%~dp0.."

REM Defaults; values in .env (if it exists) override them.
set LLM_MODEL=qwen2.5:7b
set EMBED_MODEL=bge-m3
if exist .env (
    for /f "usebackq eol=# tokens=1,* delims==" %%a in (".env") do set "%%a=%%b"
)

where ollama >nul 2>nul
if errorlevel 1 (
    echo Installing Ollama with winget...
    winget install --id Ollama.Ollama -e --accept-source-agreements --accept-package-agreements
    set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama"
)

REM Start the Ollama server only if it is not already running
REM (the Ollama app normally runs it in the background).
ollama list >nul 2>nul
if errorlevel 1 (
    start "" "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe"
    timeout /t 10 /nobreak >nul
)

echo Pulling %LLM_MODEL%...
ollama pull %LLM_MODEL%
echo Pulling %EMBED_MODEL%...
ollama pull %EMBED_MODEL%

echo Running health check...
uv run python -m app.health > scripts\health_result.txt 2>&1
type scripts\health_result.txt
echo.
echo Done. You can close this window.
pause
