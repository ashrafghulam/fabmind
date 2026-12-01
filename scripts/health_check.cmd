@echo off
REM Run only the FabMind health check (Windows). Double-click or run from the project folder.
cd /d "%~dp0.."
uv run python -m app.health > scripts\health_result.txt 2>&1
type scripts\health_result.txt
echo.
pause
