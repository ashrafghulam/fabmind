set -euo pipefail
R="$GITHUB_REPOSITORY"
gh label create 'E1 Document Q&A' --color 1f77b4 --description 'Epic: document Q&A (RAG)' --force
gh label create 'E2 Agent and tools' --color 2ca02c --description 'Epic: LangGraph agent, SQL, chart, MCP' --force
gh label create 'E3 Vision and reports' --color 9467bd --description 'Epic: wafer-map CNN and reports' --force
gh label create 'E4 Quality and safety' --color d62728 --description 'Epic: evals and guardrails' --force
gh label create 'E5 Deploy and portfolio' --color ff7f0e --description 'Epic: setup, Docker, cloud, K8s, docs' --force
gh api repos/$R/milestones -f title=v0.1 -f due_on=2026-12-13T15:59:59Z -f description='Sprint 1 (30 Nov-13 Dec): ask the papers, get cited answers, offline' > /dev/null
gh api repos/$R/milestones -f title=v0.2 -f due_on=2026-12-27T15:59:59Z -f description='Sprint 2 (14-27 Dec): agent that picks tools: search, SQL, chart' > /dev/null
gh api repos/$R/milestones -f title=v0.3 -f due_on=2027-01-10T15:59:59Z -f description='Sprint 3 (28 Dec-10 Jan): wafer map in, cited defect report out' > /dev/null
gh api repos/$R/milestones -f title=v1.0 -f due_on=2027-01-24T15:59:59Z -f description='Sprint 4 (11-24 Jan): public, documented, deployed' > /dev/null
gh issue edit 1 --repo $R --milestone v0.1 --add-label 'E5 Deploy and portfolio'
gh issue create --repo $R --title 'US-02: Ollama models and health check' --body 'As a developer, I want Ollama + embeddings running, so the app works offline.

**Acceptance criteria:** Script pulls models; health check returns OK

**Story points:** 2
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E5 Deploy and portfolio'
gh issue create --repo $R --title 'US-03: PDF and Markdown ingestion into Chroma' --body 'As an engineer, I want to ingest PDFs, so my papers are searchable.

**Acceptance criteria:** 20+ docs chunked and embedded; re-ingest skips unchanged files

**Story points:** 3
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E1 Document Q&A'
gh issue create --repo $R --title 'US-04: RAG answers with file and page citations' --body 'As an engineer, I want answers with sources, so I can trust them.

**Acceptance criteria:** Every answer lists file + page; off-topic question gets "not found"

**Story points:** 5
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E1 Document Q&A'
gh issue create --repo $R --title 'US-05: Chinese questions, Chinese answers' --body 'As an engineer, I want to ask in Chinese.

**Acceptance criteria:** Chinese question -> Chinese answer with sources

**Story points:** 2
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E1 Document Q&A'
gh issue create --repo $R --title 'US-06: FastAPI /ask endpoint' --body 'As a developer, I want FastAPI /ask, so any UI can call it.

**Acceptance criteria:** OpenAPI docs; typed request/response

**Story points:** 2
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E1 Document Q&A'
gh issue create --repo $R --title 'US-07: Streamlit chat UI' --body 'As a user, I want a chat UI.

**Acceptance criteria:** Streamlit chat with history and source links

**Story points:** 2
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E1 Document Q&A'
gh issue create --repo $R --title 'US-08: One-command docker compose up' --body 'As a recruiter, I want docker compose up to work.

**Acceptance criteria:** Fresh clone starts in one command

**Story points:** 2
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E5 Deploy and portfolio'
gh issue create --repo $R --title 'US-09: Ragas evaluation (50 questions)' --body 'As a developer, I want a Ragas eval.

**Acceptance criteria:** 50-question set; report written

**Story points:** 3
**Sprint / release:** v0.1

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.1 --label 'E4 Quality and safety'
gh issue create --repo $R --title 'US-10: Synthetic defect table (DuckDB)' --body 'As an analyst, I want a synthetic defect table.

**Acceptance criteria:** Seeded script, 10,000 rows, labeled synthetic

**Story points:** 2
**Sprint / release:** v0.2

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.2 --label 'E2 Agent and tools'
gh issue create --repo $R --title 'US-11: Text-to-SQL tool (read-only)' --body 'As an analyst, I want to ask data questions in plain words.

**Acceptance criteria:** Text-to-SQL tool; read-only user; 30-question eval

**Story points:** 5
**Sprint / release:** v0.2

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.2 --label 'E2 Agent and tools'
gh issue create --repo $R --title 'US-12: Trend chart tool (Plotly)' --body 'As an analyst, I want trend charts.

**Acceptance criteria:** Chart tool returns a Plotly chart in chat

**Story points:** 3
**Sprint / release:** v0.2

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.2 --label 'E2 Agent and tools'
gh issue create --repo $R --title 'US-13: LangGraph router picks the right tool' --body 'As a user, I want the agent to pick the right tool.

**Acceptance criteria:** LangGraph router; 40-question tool-choice eval

**Story points:** 5
**Sprint / release:** v0.2

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.2 --label 'E2 Agent and tools'
gh issue create --repo $R --title 'US-14: MCP server with 3 tools' --body 'As a developer, I want an MCP server.

**Acceptance criteria:** Lists 3 tools; tested from an MCP client

**Story points:** 3
**Sprint / release:** v0.2

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.2 --label 'E2 Agent and tools'
gh issue create --repo $R --title 'US-15: Langfuse tracing' --body 'As a developer, I want traces.

**Acceptance criteria:** Langfuse in Compose; every run traced

**Story points:** 2
**Sprint / release:** v0.2

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.2 --label 'E2 Agent and tools'
gh issue create --repo $R --title 'US-16: Wafer-map upload and ONNX CNN classification' --body 'As an engineer, I want to upload a wafer map and get its defect type.

**Acceptance criteria:** ONNX CNN returns class + confidence < 1 s

**Story points:** 5
**Sprint / release:** v0.3

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.3 --label 'E3 Vision and reports'
gh issue create --repo $R --title 'US-17: Defect report with cited causes' --body 'As an engineer, I want a defect report.

**Acceptance criteria:** Class, confidence, causes with sources; Markdown download

**Story points:** 5
**Sprint / release:** v0.3

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.3 --label 'E3 Vision and reports'
gh issue create --repo $R --title 'US-18: Prompt-injection and SQL guards' --body 'As an owner, I want injection and SQL guards.

**Acceptance criteria:** 20 attacks blocked; write SQL rejected

**Story points:** 3
**Sprint / release:** v0.3

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.3 --label 'E4 Quality and safety'
gh issue create --repo $R --title 'US-19: Follow-up questions on a report' --body 'As an engineer, I want follow-up questions on a report.

**Acceptance criteria:** Image result kept in state

**Story points:** 3
**Sprint / release:** v0.3

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.3 --label 'E3 Vision and reports'
gh issue create --repo $R --title 'US-20: Evals in CI' --body 'As a developer, I want evals in CI.

**Acceptance criteria:** Short eval set in CI; thresholds enforced

**Story points:** 3
**Sprint / release:** v0.3

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v0.3 --label 'E4 Quality and safety'
gh issue create --repo $R --title 'US-21: Public demo on Cloud Run' --body 'As a recruiter, I want a public demo link.

**Acceptance criteria:** Cloud Run deploy with sample data; link in README

**Story points:** 5
**Sprint / release:** v1.0

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v1.0 --label 'E5 Deploy and portfolio'
gh issue create --repo $R --title 'US-22: Kubernetes manifests (minikube)' --body 'As a developer, I want Kubernetes manifests.

**Acceptance criteria:** Runs on minikube; manifests in k8s/

**Story points:** 5
**Sprint / release:** v1.0

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v1.0 --label 'E5 Deploy and portfolio'
gh issue create --repo $R --title 'US-23: Architecture docs, eval report, demo video' --body 'As a reader, I want clear docs.

**Acceptance criteria:** Architecture page, eval report, 2-min demo video

**Story points:** 3
**Sprint / release:** v1.0

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v1.0 --label 'E5 Deploy and portfolio'
gh issue create --repo $R --title 'US-24: Write-up article' --body 'As a job seeker, I want a write-up.

**Acceptance criteria:** Blog/LinkedIn article with results and lessons

**Story points:** 3
**Sprint / release:** v1.0

Spec: docs/SRS.md, section 8. Working rules: CLAUDE.md.' --milestone v1.0 --label 'E5 Deploy and portfolio'
