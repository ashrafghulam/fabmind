# Sprint plan (day by day)

About 2 hours a day, mornings, Monday to Saturday. Sunday at the end of each sprint is review + retro.
Full spec: [SRS.md](SRS.md). Issues and milestones on GitHub track the same plan.

## Sprint 1: RAG core (30 Nov to 13 Dec) -> v0.1
| Day | Work |
|---|---|
| Mon 30 Nov | Sprint planning; US-01 repo skeleton + CI (done) |
| Tue 1 Dec | Fix local Python; US-02 config + health check |
| Wed 2 Dec | US-02 finish: install Ollama, pull qwen2.5:7b and bge-m3 |
| Thu 3 to Fri 4 Dec | US-03 ingestion (loader, splitter, Chroma); collect 20+ public papers |
| Sat 5 Dec | US-03 finish; backlog refinement (30 min) |
| Mon 7 to Tue 8 Dec | US-04 RAG answers with citations + "not found" rule |
| Wed 9 Dec | US-05 Chinese questions |
| Thu 10 Dec | US-06 FastAPI /ask |
| Fri 11 Dec | US-07 Streamlit chat; US-08 Docker Compose |
| Sat 12 Dec | US-09 50 eval questions + Ragas run |
| Sun 13 Dec | Sprint review: demo GIF, tag v0.1, retro, plan Sprint 2 |

## Sprint 2: Agent (14 to 27 Dec) -> v0.2
| Day | Work |
|---|---|
| Mon 14 Dec | US-10 synthetic defect table |
| Tue 15 to Thu 17 Dec | US-11 text-to-SQL tool + 30-question eval |
| Fri 18 Dec | US-12 chart tool |
| Sat 19 Dec | US-12 finish; backlog refinement |
| Mon 21 to Wed 23 Dec | US-13 LangGraph router + 40-question tool-choice eval |
| Thu 24 to Fri 25 Dec | US-14 MCP server |
| Sat 26 Dec | US-15 Langfuse traces |
| Sun 27 Dec | Sprint review: tag v0.2, retro, plan Sprint 3 |

## Sprint 3: Agent depth (28 Dec to 10 Jan) -> v0.3
| Day | Work |
|---|---|
| Mon 28 to Tue 29 Dec | US-16 plug-in tool interface + optional wafer-map CNN tool |
| Wed 30 Dec to Fri 1 Jan | US-17 multi-step planner + cited summary |
| Sat 2 Jan | US-17 finish; backlog refinement |
| Mon 4 to Tue 5 Jan | US-19 conversation memory |
| Wed 6 to Thu 7 Jan | US-18 injection + SQL guards |
| Fri 8 to Sat 9 Jan | US-20 evals in CI |
| Sun 10 Jan | Sprint review: tag v0.3, retro, plan Sprint 4 |

## Sprint 4: Ship and show it is general (11 to 24 Jan) -> v1.0
| Day | Work |
|---|---|
| Mon 11 to Wed 13 Jan | US-21 Cloud Run demo |
| Thu 14 to Fri 15 Jan | US-22 Kubernetes on minikube |
| Sat 16 Jan | US-22 finish; backlog refinement |
| Mon 18 to Wed 20 Jan | US-23 docs, eval report, demo video |
| Thu 21 Jan | US-25 second demo domain (config only) |
| Fri 22 to Sat 23 Jan | US-24 write-up |
| Sun 24 Jan | Final review: tag v1.0, retro, resume lines |

If time slips: cut US-24 first, then US-22, then the optional CNN plug-in in US-16 (SRS section 10).
