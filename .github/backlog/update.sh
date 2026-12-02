set -euo pipefail
R="$GITHUB_REPOSITORY"
body() { printf '%s\n\n**Acceptance criteria:** %s\n\n**Story points:** %s\n**Sprint / release:** %s\n\nSpec: docs/SRS.md v1.1, section 8. Working rules: CLAUDE.md.' "$1" "$2" "$3" "$4"; }
gh issue edit 5 --repo $R --body "$(body 'As an engineer, I want answers with sources, so I can trust them.' 'Hybrid retrieval (vector + BM25) with reranking; every answer lists file + page; off-topic question gets "not found".' 5 v0.1)"
gh issue edit 16 --repo $R --body "$(body 'As a developer, I want traces.' 'Langfuse in Compose; every run traced with latency and token counts; numbers in the eval report.' 2 v0.2)"
gh issue edit 18 --repo $R --body "$(body 'As a user, I want the agent to plan multi-step tasks.' 'Planner splits a question into steps across tools (e.g. SQL -> doc search -> summary); retries on tool errors, step limit and fallback answer; cited Markdown answer; 15-task eval.' 5 v0.3)"
