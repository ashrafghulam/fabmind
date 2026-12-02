# Devlog

- 2026-11-30: Sprint 1 planning. US-01 repo skeleton: uv, ruff, mypy, pytest, GitHub Actions CI.
- 2026-11-30: US-01 merged (PR #2, CI green). Backlog set up: 4 milestones, 23 issues, epic labels, project board, day-by-day sprint plan.
- 2026-12-01: US-02 config (pydantic-settings), Ollama health check with mocked tests, model setup scripts (sh + Windows cmd).
- 2026-12-01: US-02 health check OK on laptop with qwen2.5:3b + bge-m3. qwen2.5:7b failed to load (not enough free RAM: 'unable to allocate CPU buffer'); laptop uses LLM_MODEL=qwen2.5:3b in .env. Fixed setup script starting a second Ollama server; health check now shows Ollama's error text.
- 2026-12-01: Reframed FabMind as a general agentic RAG system (semiconductor = demo domain). Sprint 3 now agent depth: plug-in tool interface (CNN optional), multi-step planning, memory. Added US-25 second demo domain. SRS v1.1.
- 2026-12-03: US-03 run on laptop (WSL Ubuntu, bge-m3 on CPU): 22 arXiv papers -> 1512 chunks; second run skipped all files. Windows Smart App Control blocked chromadb/langchain DLLs, so the laptop now runs Python inside WSL. Folder README excluded from the index.
- 2026-12-03: Added a status report generator (scripts/work_report.py): daily, sprint, story, schedule, PR, commit and blocker sheets built from GitHub, git and docs; blockers.csv records problems and fixes so far.
