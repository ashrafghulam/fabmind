# FabMind: Semiconductor AI Assistant
## Software Requirements Specification and 8-Week Project Plan

Author: Ghulam Ashraf (高睿廷) · Version 1.1 · 1 Dec 2026

> v1.1 change (also adds hybrid search + reranking in US-04, retries/step limit in US-17, latency and token numbers in US-15): FabMind is framed as a **general agentic RAG system** (any documents + any SQL database); semiconductor wafer-defect data is the demo domain. The wafer-map CNN becomes one small optional tool, and Sprint 3 focuses on agent depth (multi-step planning, memory) instead of vision. US-25 adds a second demo domain to prove the system is general.
Schedule: 4 two-week sprints, 30 Nov 2026 to 24 Jan 2027

---

## 1. Overview

FabMind is an open-source **agentic RAG system**: it answers questions over any document collection with cited sources, queries any SQL database in plain language, and plans multi-step tasks with tools. It shows the LLM skills AI engineer job posts ask for (RAG, agents, tool calling, MCP, evals, local models, Docker, cloud, Kubernetes).

The core is domain-agnostic: documents, database schema and tools are configuration. The demo domain is semiconductor wafer defects (public papers + a synthetic defect table), with my thesis wafer-map CNN as one optional plug-in tool. A second demo domain (US-25) shows the same code works elsewhere.

**Problem.** Engineers who study wafer defects jump between papers, defect records and image tools. They cannot ask one plain question such as "Which defect type rose last week, and what usually causes it?"

**Vision.** A chat assistant that answers with cited sources, queries tabular data, plans multi-step tasks across tools, and remembers the conversation. In the demo domain it can also classify an uploaded wafer map through a plug-in tool.

**Users (personas)**
- **Process engineer**: asks questions in English or Traditional Chinese, wants cited answers.
- **Data analyst**: asks for trends and charts from defect records.
- **Recruiter / interviewer**: opens the demo and README, checks the eval numbers.

**In scope**: document Q&A (RAG), LangGraph agent with tools, multi-step planning, conversation memory, MCP server, a pluggable tool interface (wafer-map CNN as the example plug-in), evals, guardrails, Docker, a cloud demo, local Kubernetes, a second demo domain.

**Out of scope**: real fab data, hardware or equipment integration, user accounts and billing, training an LLM from scratch.

**Data honesty rules**
- Wafer maps come only from the public WM-811K dataset.
- Documents are public papers, open course notes and my own published papers.
- Lot and production records are synthetic; README and UI label them **synthetic**.
- The app never claims to be used in a real fab.

---

## 2. Skills map

| Skill | Demand in job posts | Sprint | Proof in the repo |
|---|---|---|---|
| RAG, embeddings, vector search | Very high | 1 | Cited answers + Chroma index |
| LangChain | Very high | 1 | RAG chain module |
| Local LLMs (Ollama) | High | 1 | Runs offline on a laptop |
| Docker, Docker Compose | Very high | 1 | One-command start |
| FastAPI | High | 1 | REST API + OpenAPI docs |
| Evals (Ragas) | High | 1, 2 | Eval report with numbers |
| LangGraph agents, tool calling | Very high | 2 | Agent graph + tools |
| MCP | Growing | 2 | MCP server exposing tools |
| Tracing (Langfuse) | Medium | 2 | Trace screenshots |
| SQL | High | 2 | Text-to-SQL tool on DuckDB |
| Multi-step agents, memory | Very high | 3 | Planner + state across turns |
| Pluggable tools (CV example) | Medium | 3 | Wafer-map CNN as optional tool |
| Guardrails | Medium | 3 | Injection + SQL checks with tests |
| Cloud (GCP Cloud Run) | Medium | 4 | Public demo link |
| Kubernetes basics | Medium | 4 | Manifests on minikube |
| CI/CD (GitHub Actions) | Medium | 1 to 4 | Tests + lint on every push |

Already strong (reused): Python, PyTorch, thesis CNN, Streamlit, pandas, statistical evaluation, Git.

---

## 3. Method: solo Scrum

- 4 two-week sprints; each ends with a tagged release (v0.1, v0.2, v0.3, v1.0).
- **Capacity**: about 2 hours a day, 6 days a week (about 15 h/week, 30 h/sprint). 1 story point ≈ 1.5 hours → target velocity 20 points/sprint.
- **Roles**: I am product owner, Scrum master and developer. Claude Code builds with me; I review, test and explain every part.

| Ceremony | When | Length | Output |
|---|---|---|---|
| Sprint planning | First Monday | 45 min | Sprint goal + chosen stories |
| Daily check-in | Each working day | 5 min | One line in `docs/devlog.md` |
| Backlog refinement | Middle Saturday | 30 min | Stories split and estimated |
| Sprint review | Last Sunday | 30 min | Demo GIF + release tag |
| Retrospective | Last Sunday | 15 min | Keep one thing, change one thing (`docs/retro.md`) |

**Tools**: GitHub Projects board (Backlog, To do, In progress, Review, Done), one GitHub Issue per story, Milestones = releases.

**Git workflow**: trunk-based. Branch `feat/US-xx`, pull request into `main`, CI must pass, merge with `Closes #n`. Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

**Definition of Done (story)**
- [ ] Merged to `main` with CI green (ruff, mypy, pytest)
- [ ] Unit tests for new logic; app still starts with `docker compose up`
- [ ] README/docs updated
- [ ] Acceptance criteria checked by hand
- [ ] No secrets committed; data labeled public or synthetic
- [ ] I can explain the code in my own words

**Definition of Done (sprint)**: release tag, 1-minute demo GIF in README, eval numbers updated, one resume line drafted.

---

## 4. Requirements

### Functional

| ID | Requirement | Priority | Sprint |
|---|---|---|---|
| FR-1 | Ingest PDF and Markdown: chunk, embed, store in a vector DB | Must | 1 |
| FR-2 | Answer from documents with source file and page for every claim | Must | 1 |
| FR-3 | Say "not found in the documents" when retrieval finds nothing relevant | Must | 1 |
| FR-4 | Accept English and Traditional Chinese; answer in the question's language | Should | 1 |
| FR-5 | Chat UI keeps conversation history in one session | Must | 1 |
| FR-6 | Agent chooses a tool per question: document search, SQL or chart | Must | 2 |
| FR-7 | Text-to-SQL on the synthetic defect table (read-only) | Must | 2 |
| FR-8 | Chart tool draws a trend from a SQL result | Should | 2 |
| FR-9 | MCP server exposes search, SQL and classify tools | Should | 2 |
| FR-10 | Plug-in tool interface; example: wafer-map CNN returns class + confidence (optional) | Should | 3 |
| FR-11 | Agent plans multi-step tasks across tools and writes a cited summary | Must | 3 |
| FR-12 | Block prompt injection; never run SQL that writes data | Must | 3 |
| FR-13 | `make eval` runs the test sets and writes a metrics report | Must | 1 to 3 |
| FR-14 | Public demo on Cloud Run with sample data | Should | 4 |
| FR-15 | Follow-up questions reuse earlier results (conversation memory) | Must | 3 |
| FR-16 | Documents, DB schema and tools set by config; a second domain runs without code changes | Must | 4 |

### Non-functional

| ID | Requirement | Target |
|---|---|---|
| NFR-1 | Latency on laptop CPU, 3B–8B model | 95% of answers < 15 s |
| NFR-2 | Fully offline with Ollama | No cloud key for the core app |
| NFR-3 | One-command start | `docker compose up` on a clean machine |
| NFR-4 | Faithfulness (Ragas) | ≥ 0.80 |
| NFR-5 | Test coverage of core modules | ≥ 70% |
| NFR-6 | Every agent step traced | Tool, input, output, tokens, time |
| NFR-7 | Secrets only in `.env` | CI secret scan passes |
| NFR-8 | Agent DB user is read-only | Write queries rejected |
| NFR-9 | Code quality | ruff + mypy pass in CI |
| NFR-10 | Documentation | README, architecture, eval report, demo GIF |

**Constraints**: one developer, ~15 h/week, laptop without a large GPU (CNN trained on the lab server; app runs inference only), free cloud tiers only.

**Assumptions**: a small Ollama model (Qwen2.5 7B or Llama 3.2 3B) runs fast enough; public wafer-defect papers are enough for the document set.

---

## 5. Tech stack and dependencies

Python 3.11, dependencies managed with `uv` in `pyproject.toml`.

| Layer | Tool | Sprint |
|---|---|---|
| LLM runtime | Ollama (Qwen2.5 7B or Llama 3.2 3B) | 1 |
| Embeddings | bge-m3 (English + Chinese) | 1 |
| Vector DB | Chroma (FAISS fallback) | 1 |
| Orchestration | LangChain, then LangGraph | 1, 2 |
| API | FastAPI + Pydantic | 1 |
| UI | Streamlit | 1 |
| Defect records | DuckDB (synthetic) | 2 |
| Charts | Plotly | 2 |
| Tool protocol | MCP Python SDK | 2 |
| Tracing | Langfuse (self-hosted in Compose) | 2 |
| Evals | Ragas + pytest | 1 to 3 |
| Vision | PyTorch thesis CNN → ONNX Runtime | 3 |
| Guardrails | Rule checks + LLM judge | 3 |
| Packaging | Docker, Docker Compose | 1 |
| CI | GitHub Actions (ruff, mypy, pytest) | 1 to 4 |
| Cloud | Google Cloud Run (free tier) | 4 |
| K8s | minikube | 4 |

**Build order**
1. Ollama + embeddings → document ingestion (FR-1).
2. Ingestion → RAG chain (FR-2, FR-3) → FastAPI → Streamlit.
3. Docker Compose wraps 1–2 before Sprint 1 ends.
4. RAG chain becomes the first agent tool; SQL tool needs the synthetic DuckDB table.
5. Tools before the MCP server (it only re-exposes them).
6. Multi-step planner and memory on top of the router; CNN plug-in tool added through the same tool interface.
7. Guardrails wrap the finished agent; cloud and K8s deploy the frozen v0.3 image.

---

## 6. Architecture

### Components and deployment

```mermaid
flowchart TB
  client[MCP client] --> mcp[MCP server]
  user[User in a browser] --> ui[Streamlit chat UI]
  subgraph compose[Docker Compose · same images on Cloud Run and minikube]
    ui --> api[FastAPI /ask]
    api --> agent[LangGraph agent<br/>router · state · guardrails]
    agent --> ollama[Ollama<br/>local LLM + embeddings]
    agent --> search[Doc search<br/>RAG chain]
    agent --> sql[Text-to-SQL<br/>read-only]
    agent --> chart[Chart<br/>Plotly]
    agent --> classify[Classify<br/>thesis CNN, ONNX]
    agent --> report[Report<br/>Markdown]
    mcp --> search
    mcp --> sql
    mcp --> classify
    search --> chroma[(Chroma<br/>vector index)]
    sql --> duck[(DuckDB<br/>synthetic data)]
    classify --> maps[(Wafer maps<br/>public WM-811K)]
    agent -.-> langfuse[(Langfuse traces)]
  end
```

### Class diagram

```mermaid
classDiagram
  class FabMindAgent {
    state: AgentState
    +ask(question) Answer
  }
  class Guard {
    +check_input(text) bool
    +check_sql(sql) bool
  }
  class AgentState {
    messages: list~Message~
    image_result: Prediction
    sql_result: Table
  }
  class Answer {
    text: str
    sources: list~Chunk~
    chart: Figure
  }
  class Tool {
    <<abstract>>
    name: str
    +run(input) ToolResult
  }
  class Retriever {
    +search(q, k) list~Chunk~
  }
  class WaferClassifier {
    +predict(img) Prediction
  }
  class Chunk {
    text
    source
    page
    lang
  }
  class Prediction {
    label
    confidence
  }
  FabMindAgent --> Guard
  FabMindAgent --> AgentState
  FabMindAgent ..> Answer : returns
  FabMindAgent --> "1..*" Tool : uses
  Tool <|-- DocSearchTool
  Tool <|-- SqlTool
  Tool <|-- ChartTool
  Tool <|-- ClassifyTool
  Tool <|-- ReportTool
  DocSearchTool --> Retriever
  Retriever --> Chunk
  ClassifyTool --> WaferClassifier
  WaferClassifier --> Prediction
```

### Key sequences

**A. Document question (Sprint 1)**
1. User asks in the chat UI; FastAPI passes it to the agent.
2. `Guard.check_input` rejects prompt-injection text.
3. `DocSearchTool` runs hybrid retrieval (vector search in Chroma + BM25 keyword search), reranks, and keeps the top-5 chunks.
4. LLM answers only from those chunks, citing file and page.
5. If no chunk passes the relevance threshold → "not found in the documents".

**B. Data question (Sprint 2)**
1. Router sends "Which defect type rose last week?" to `SqlTool`.
2. LLM writes SQL from the schema; `Guard.check_sql` allows only `SELECT`.
3. DuckDB returns rows; `ChartTool` draws the trend.
4. Agent answers in words + chart, labeled synthetic.

**C. Multi-step task (Sprint 3)**
1. User asks: "Which defect type rose most last month, and what usually causes it?"
2. Planner splits it into steps: `SqlTool` (find the type) → `DocSearchTool` (causes) → `ReportTool` (cited summary).
3. Results of each step are stored in `AgentState`.
4. The answer cites the SQL result and the document sources.
5. Follow-up questions ("and the month before?") reuse the stored results.
6. Optional plug-in: if a wafer map is uploaded, `ClassifyTool` (ONNX CNN) adds class + confidence as one more step.

---

## 7. Data model and evaluation

| Store | Contents | Source |
|---|---|---|
| Chroma `docs` | chunk text, embedding, file, page, language | Public papers, course notes, my papers |
| DuckDB `defect_records` | lot_id, wafer_id, date, tool_id, defect_type, confidence | **Synthetic**, seeded script |
| `data/samples/` | Wafer-map images for the demo | Public WM-811K |
| Langfuse DB | Traces | Generated at run time |

| Eval set | Size | Metric | Target |
|---|---|---|---|
| RAG questions with known answers | 50 (25 EN, 25 ZH) | Faithfulness / answer relevancy | ≥ 0.80 / ≥ 0.75 |
| Unanswerable questions | 10 | Correct "not found" | ≥ 90% |
| Agent tool choice | 40 | Right tool / task completed | ≥ 90% / ≥ 80% |
| Text-to-SQL | 30 | Result matches hand-written SQL | ≥ 85% |
| Wafer maps (WM-811K test split) | — | ONNX vs PyTorch macro-F1 | within 0.005 |
| Prompt-injection attempts | 20 | Blocked | 100% |

Results go to `docs/eval_report.md` every sprint, failures included.

---

## 8. Product backlog (25 stories, 75 points)

Epics: E1 Document Q&A · E2 Agent and tools · E3 Agent depth and plug-ins · E4 Quality and safety · E5 Deploy and portfolio

| ID | User story | Acceptance criteria | Pts | Sprint |
|---|---|---|---|---|
| US-01 | As a developer, I want a repo skeleton with CI, so every change is checked | uv project, ruff, mypy, pytest on push; CI badge in README | 2 | 1 |
| US-02 | As a developer, I want Ollama + embeddings running, so the app works offline | Script pulls models; health check returns OK | 2 | 1 |
| US-03 | As an engineer, I want to ingest PDFs, so my papers are searchable | 20+ docs chunked and embedded; re-ingest skips unchanged files | 3 | 1 |
| US-04 | As an engineer, I want answers with sources, so I can trust them | Hybrid retrieval (vector + BM25) with reranking; every answer lists file + page; off-topic question gets "not found" | 5 | 1 |
| US-05 | As an engineer, I want to ask in Chinese | Chinese question → Chinese answer with sources | 2 | 1 |
| US-06 | As a developer, I want FastAPI `/ask`, so any UI can call it | OpenAPI docs; typed request/response | 2 | 1 |
| US-07 | As a user, I want a chat UI | Streamlit chat with history and source links | 2 | 1 |
| US-08 | As a recruiter, I want `docker compose up` to work | Fresh clone starts in one command | 2 | 1 |
| US-09 | As a developer, I want a Ragas eval | 50-question set; report written | 3 | 1 |
| US-10 | As an analyst, I want a synthetic defect table | Seeded script, 10,000 rows, labeled synthetic | 2 | 2 |
| US-11 | As an analyst, I want to ask data questions in plain words | Text-to-SQL tool; read-only user; 30-question eval | 5 | 2 |
| US-12 | As an analyst, I want trend charts | Chart tool returns a Plotly chart in chat | 3 | 2 |
| US-13 | As a user, I want the agent to pick the right tool | LangGraph router; 40-question tool-choice eval | 5 | 2 |
| US-14 | As a developer, I want an MCP server | Lists 3 tools; tested from an MCP client | 3 | 2 |
| US-15 | As a developer, I want traces | Langfuse in Compose; every run traced with latency and token counts; numbers in the eval report | 2 | 2 |
| US-16 | As a developer, I want a plug-in tool interface, so new tools are easy to add | Tool base class + registry; wafer-map ONNX CNN added as an optional plug-in (class + confidence < 1 s) | 3 | 3 |
| US-17 | As a user, I want the agent to plan multi-step tasks | Planner splits a question into steps across tools (e.g. SQL → doc search → summary); retries on tool errors, step limit and fallback answer; cited Markdown answer; 15-task eval | 5 | 3 |
| US-18 | As an owner, I want injection and SQL guards | 20 attacks blocked; write SQL rejected | 3 | 3 |
| US-19 | As a user, I want follow-up questions to work | Conversation memory: earlier results kept in agent state; 10 follow-up eval cases | 3 | 3 |
| US-20 | As a developer, I want evals in CI | Short eval set in CI; thresholds enforced | 3 | 3 |
| US-21 | As a recruiter, I want a public demo link | Cloud Run deploy with sample data; link in README | 5 | 4 |
| US-22 | As a developer, I want Kubernetes manifests | Runs on minikube; manifests in `k8s/` | 5 | 4 |
| US-23 | As a reader, I want clear docs | Architecture page, eval report, 2-min demo video | 3 | 4 |
| US-24 | As a job seeker, I want a write-up | Blog/LinkedIn article with results and lessons | 3 | 4 |
| US-25 | As a recruiter, I want to see it is general | Second demo domain (another public document set + table) runs by config only; short eval | 3 | 4 |

Sprint totals: S1 = 23, S2 = 20, S3 = 17, S4 = 19.

---

## 9. Sprint plan

```mermaid
gantt
  title FabMind sprints (each ends in a tagged release)
  dateFormat YYYY-MM-DD
  section Sprints
  Sprint 1 RAG core        :s1, 2026-11-30, 14d
  Sprint 2 Agent           :s2, 2026-12-14, 14d
  Sprint 3 Agent depth     :s3, 2026-12-28, 14d
  Sprint 4 Ship            :s4, 2027-01-11, 14d
  section Releases
  v0.1 RAG eval passes     :milestone, 2026-12-13, 0d
  v0.2 right tool 90%      :milestone, 2026-12-27, 0d
  v0.3 plans + memory      :milestone, 2027-01-10, 0d
  v1.0 demo live           :milestone, 2027-01-24, 0d
```

| Sprint | Goal | Stories | Pts | Release | Resume line |
|---|---|---|---|---|---|
| 1 | Ask the papers, get cited answers, offline | US-01–09 | 23 | v0.1 | Built a local RAG assistant (Ollama, LangChain, Chroma, FastAPI, Docker) with Ragas evaluation |
| 2 | Agent that picks tools: search, SQL, chart | US-10–15 | 20 | v0.2 | Built a LangGraph agent with tool calling, text-to-SQL and an MCP server, traced in Langfuse |
| 3 | Agent depth: planning, memory, plug-ins, guardrails | US-16–20 | 17 | v0.3 | Added multi-step planning, conversation memory, a plug-in tool interface and guardrails to an LLM agent, with evals in CI |
| 4 | Public, documented, deployed, general | US-21–25 | 19 | v1.0 | Deployed on Google Cloud Run and Kubernetes; showed the same system on a second domain |

**Sprint 1 day by day (≈2 h/day, mornings)**
1. Mon 30 Nov: sprint planning; repo, issues, board (US-01).
2. Tue–Wed: CI (ruff, mypy, pytest); install Ollama, pull models (US-01, US-02).
3. Thu–Sat: loader, splitter, Chroma ingestion; collect 20+ public papers (US-03).
4. Mon 7–Wed 9 Dec: RAG chain with citations + "not found" rule; Chinese questions (US-04, US-05).
5. Thu 10–Fri 11: FastAPI `/ask`, Streamlit chat, Docker Compose (US-06–08).
6. Sat 12: 50 eval questions, run Ragas (US-09).
7. Sun 13: sprint review (demo GIF, tag v0.1), retro, plan Sprint 2.

---

## 10. Risks and repo structure

| Risk | Effect | Fallback |
|---|---|---|
| Local model too slow | Answers > 15 s | 3B model, or Ollama on the lab GPU server via SSH |
| Interviews/teaching take sprint time | Stories slip | Sprint 4 has spare points; cut US-24, then US-22 |
| Text-to-SQL wrong answers | Bad analyst answers | Few-shot examples, schema notes, SQL eval in CI |
| Too few public documents | Thin RAG answers | Add open course notes, arXiv surveys |
| Scope creep | Nothing finished | New ideas go to the backlog, never into a running sprint |

```
fabmind/
  app/
    api/          # FastAPI routes
    rag/          # loader, splitter, retriever, chain
    agent/        # LangGraph graph, router, state
    tools/        # search, sql, chart, classify, report
    vision/       # ONNX model + preprocessing
    guards/       # injection and SQL checks
    mcp_server/   # MCP tool server
  ui/             # Streamlit chat
  data/           # synthetic generator, samples/
  evals/          # question sets + Ragas runner
  k8s/            # Kubernetes manifests
  docs/           # SRS.md, architecture, eval_report, devlog, retro
  tests/
  docker-compose.yml
  pyproject.toml
  CLAUDE.md
  README.md
```
