set -euo pipefail
R="$GITHUB_REPOSITORY"
gh label edit "E3 Vision and reports" --repo $R --name "E3 Agent depth and plug-ins" --description "Epic: planning, memory, plug-in tools" || true
edit() { gh issue edit "$1" --repo $R --title "$2" --body "$3"; }
edit 17 "US-16: Plug-in tool interface (+ optional wafer-map CNN tool)" "As a developer, I want a plug-in tool interface, so new tools are easy to add.

**Acceptance criteria:** Tool base class + registry; wafer-map ONNX CNN added as an optional plug-in (class + confidence < 1 s).

**Story points:** 3
**Sprint / release:** v0.3

Spec: docs/SRS.md v1.1, section 8. Working rules: CLAUDE.md."
edit 18 "US-17: Multi-step planning with cited summary" "As a user, I want the agent to plan multi-step tasks.

**Acceptance criteria:** Planner splits a question into steps across tools (e.g. SQL -> doc search -> summary); cited Markdown answer; 15-task eval.

**Story points:** 5
**Sprint / release:** v0.3

Spec: docs/SRS.md v1.1, section 8. Working rules: CLAUDE.md."
edit 20 "US-19: Conversation memory for follow-up questions" "As a user, I want follow-up questions to work.

**Acceptance criteria:** Conversation memory: earlier results kept in agent state; 10 follow-up eval cases.

**Story points:** 3
**Sprint / release:** v0.3

Spec: docs/SRS.md v1.1, section 8. Working rules: CLAUDE.md."
gh api -X PATCH "repos/$R/milestones/3" -f description="Sprint 3 (28 Dec-10 Jan): agent depth - planning, memory, plug-in tools, guardrails" > /dev/null || true
gh api -X PATCH "repos/$R/milestones/4" -f description="Sprint 4 (11-24 Jan): public, documented, deployed, shown on a second domain" > /dev/null || true
gh issue create --repo $R --title "US-25: Second demo domain (config only)" --milestone v1.0 --label "E5 Deploy and portfolio" --body "As a recruiter, I want to see that the system is general.

**Acceptance criteria:** A second demo domain (another public document set + table) runs by config only, with no code changes; short eval.

**Story points:** 3
**Sprint / release:** v1.0

Spec: docs/SRS.md v1.1, section 8. Working rules: CLAUDE.md."
