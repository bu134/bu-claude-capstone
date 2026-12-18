# Claude Cap — AI-Powered SDLC Pipeline

**Capstone 2 of 3 | EPAM QE with AI | Claude Code CLI implementation**

This project implements the same AI-driven SDLC pipeline as the GHC capstone but uses **Claude Code CLI-specific capabilities**: subagents, hooks, memory, Artifact publishing, built-in Tasks, and Plan mode. All three capstones are independent.

---

## Project Identity

| Field | Value |
|---|---|
| JIRA Story | Any story key — provided at run start |
| GitHub Repo | bu134/bu-claude-capstone |
| Default Branch | `bumain` |
| Feature Branch | `claude-cap/[STORY_KEY]` (generated per run) |
| Confluence Space | kb.epam.com (personal space) |
| Confluence Page Prefix | `Claude Cap — [STORY_KEY] —` |

---

## Prerequisites

Set these environment variables before starting a session:
```
JIRA_PERSONAL_TOKEN=<your JIRA PAT>
CONFLUENCE_PERSONAL_TOKEN=<your Confluence PAT>
```
The MCP servers in `.claude/settings.json` read these values at startup. Never commit them.

---

## Pipeline Phases

| Phase | Agent | Output artifact |
|-------|-------|----------------|
| 0 | requirements-agent | `artifacts/requirements.md` |
| 1 | architecture-agent | `artifacts/architecture.md` |
| 2 | design-review-agent | `artifacts/design-review.md` |
| 3 | impl-plan-agent | `artifacts/impl-plan.md` |
| 4 | implementation-agent | `src/` files, feature branch commit |
| 5 | code-review-agent | `artifacts/code-review.md` |
| 6 | verification-agent | `artifacts/verification.md` + **Artifact URL** (traceability) |
| 7 | pr-agent | `artifacts/pr-description.md` + GitHub PR |
| 8 | confluence-agent | Confluence pages + **Artifact URL** (token dashboard) |

---

## How to Run

**Start a full run:**
```
Use the orchestrator agent to run the full SDLC pipeline for EPMCDMETST-71343.
```

**Resume from a specific phase:**
```
Resume the pipeline from Phase 5 code review for EPMCDMETST-71343.
```

**Caveman mode (token-efficient):**
```
[CAVEMAN] Use the orchestrator agent to run the pipeline for EPMCDMETST-71343.
```

---

## Claude-Specific Capabilities

| Capability | Used where | GHC equivalent |
|---|---|---|
| **Subagents** (`.claude/agents/`) | All 9 phases | `agents/*.prompt.md` (Copilot-only format) |
| **Artifact publishing** (live URLs) | Phase 6 + Phase 8 | Local HTML files only — not shareable |
| **Hooks** (`PostToolUse`, `PreToolUse`) | Every write, Bash safety gate | None — requires `.git/hooks/pre-commit` only |
| **Memory** | Orchestrator writes after every run | None — GHC has no cross-session memory |
| **Tasks** (`TaskCreate`/`TaskUpdate`) | Orchestrator, all phases | Manual `pipeline-status.md` updates only |
| **Plan mode** (`EnterPlanMode`) | Before Phase 1 + Phase 4 | None |
| **MCP in `settings.json`** | JIRA + Confluence | `.vscode/mcp.json` (VS Code only) |

---

## Hook Behaviour

**PostToolUse (Write/Edit):** Every file write appends a timestamped entry to `runs/hook-activity.log` automatically — no agent code required.

**PreToolUse (Bash):** Blocks any `git push` targeting `main` or `master`. Exits with code 2 before the command runs.

---

## Artifact Publishing

After a completed run, two live `claude.ai` Artifact URLs are published:

- **Traceability Report** — FR/NFR requirements mapped to source files and test cases (Phase 6)
- **Token Efficiency Dashboard** — full vs caveman-compressed token counts, bar chart (Phase 8)

These are shareable URLs accessible from any browser — unlike the GHC equivalent which are local HTML files only.

---

## Caveman Mode

Prefix any agent invocation with `[CAVEMAN]` to apply the 4 token-compression rules defined in `caveman-draft.md`. Token estimates: full ~17,100 total vs caveman ~10,260 total (~40% reduction). Phase 8 publishes the comparison as an Artifact.

---

## Memory

The orchestrator writes a project memory entry after every run, recording: run ID, JIRA story, phases completed, Artifact URLs, PR URL, Confluence pages. Future sessions in this directory recall prior runs automatically.

---

## MCP Tools Available

- `mcp__jira-mcp__*` — JIRA read/write (jiraeu.epam.com)
- `mcp__confluence-mcp__*` — Confluence read/write (kb.epam.com)
