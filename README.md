# bu-claude-capstone

**AI-Powered Documentation Sync Pipeline — Claude Code CLI Implementation**
**EPAM QE with AI Course | Capstone 2 of 3**

> This project demonstrates a fully agentic SDLC documentation pipeline driven by **Claude Code CLI**. Given any JIRA story key, the pipeline extracts requirements, produces architecture and design artifacts, implements and reviews code, verifies evidence, raises a GitHub PR, and publishes everything to Confluence — using Claude-specific capabilities not available in other AI coding tools.

**Last Updated:** 2026-12-18
**Author:** Abhishek Udayashankar
**Course:** EPAM QE with AI

---

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [How to Run](#how-to-run)
5. [Pipeline Phases](#pipeline-phases)
6. [Claude-Specific Capabilities](#claude-specific-capabilities)
7. [Benefits](#benefits)
8. [Known Limitations](#known-limitations)
9. [Configuration](#configuration)
10. [Project Structure](#project-structure)

---

## Overview

This pipeline reads a JIRA user story and drives a 9-phase SDLC process end-to-end:

```
JIRA Story → Requirements → Architecture → Design Review → Implementation Plan
           → Implementation → Code Review → Verification → PR → Confluence
```

Each phase is a dedicated Claude subagent in `.claude/agents/`. The orchestrator coordinates all phases, tracks progress via built-in Tasks, and publishes two live Artifacts (traceability report and token efficiency dashboard) to claude.ai.

**What makes this different from a standard pipeline:**
- Works for **any JIRA story** — provide the key at run start
- **No manual steps** between phases — fully agentic with configurable HITL gates
- **Claude Artifacts** produce shareable live URLs, not just local files
- **Hooks** in `settings.json` auto-log every file write without any agent code
- **Memory** persists run history across Claude Code sessions

---

## Prerequisites

### Software
- [Claude Code CLI](https://claude.ai/code) installed and authenticated
- Python 3.9+ with `playwright` installed (`pip install playwright && playwright install chromium`)
- [GitHub CLI](https://cli.github.com/) (`gh`) authenticated to your GitHub account
- `uvx` available (`pip install uv`)
- `mcp-atlassian` available via `uvx mcp-atlassian`

### Environment Variables

Set these before starting a Claude Code session in this directory:

```bash
# Windows (PowerShell)
$env:JIRA_PERSONAL_TOKEN = "your-jira-pat"
$env:CONFLUENCE_PERSONAL_TOKEN = "your-confluence-pat"

# Windows (CMD)
set JIRA_PERSONAL_TOKEN=your-jira-pat
set CONFLUENCE_PERSONAL_TOKEN=your-confluence-pat

# macOS / Linux
export JIRA_PERSONAL_TOKEN=your-jira-pat
export CONFLUENCE_PERSONAL_TOKEN=your-confluence-pat
```

**Where to get tokens:**
- JIRA PAT: `jiraeu.epam.com` → Profile → Personal Access Tokens
- Confluence PAT: `kb.epam.com` → Profile → Personal Access Tokens

> **Security note:** These tokens are read from environment variables only. They are never written to any file, never committed to git, and never logged.

---

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/bu134/bu-claude-capstone.git
cd bu-claude-capstone

# 2. Set environment variables (see Prerequisites)

# 3. Open Claude Code CLI in this directory
claude

# 4. Invoke the orchestrator
> Use the orchestrator agent to run the full SDLC pipeline.
```

The orchestrator will ask for a JIRA story key (default: `EPMCDMETST-71343`) and begin Phase 0.

---

## How to Run

### Full Run (default story)

```
Use the orchestrator agent to run the full SDLC pipeline.
```

### Full Run (specific story)

```
Use the orchestrator agent to run the pipeline for PROJ-1234.
```

### Resume from a Phase

```
Resume the pipeline from Phase 5 code review.
```

### Caveman Mode (40% fewer tokens)

```
[CAVEMAN] Use the orchestrator agent to run the pipeline for EPMCDMETST-71343.
```

Caveman mode applies 4 compression rules (defined in `caveman-draft.md`) that reduce token usage by ~40% while producing identical pipeline artifacts.

### Run a Single Phase Directly

You can invoke any agent independently:

```
Use the requirements-agent for story EPMCDMETST-71343.
```

```
Use the verification-agent for story EPMCDMETST-71343.
```

---

## Pipeline Phases

| Phase | Agent | Input | Output |
|-------|-------|-------|--------|
| 0 | `requirements-agent` | JIRA story (MCP) | `artifacts/requirements.md` — FR/NFR tables |
| 1 | `architecture-agent` | requirements.md | `artifacts/architecture.md` — component diagram, API contract, ADRs |
| 2 | `design-review-agent` | architecture.md | `artifacts/design-review.md` — 6-criterion gate with verdict |
| 3 | `impl-plan-agent` | requirements.md + architecture.md | `artifacts/impl-plan.md` — task breakdown, sprint plan, risk register |
| 4 | `implementation-agent` | impl-plan.md | `src/` files, committed to `claude-cap/[STORY_KEY]` branch |
| 5 | `code-review-agent` | `src/` | `artifacts/code-review.md` — BLOCKER/MAJOR/MINOR findings |
| 6 | `verification-agent` | JIRA key + requirements.md | `artifacts/verification.md` + **Traceability Artifact URL** |
| 7 | `pr-agent` | All artifacts | `artifacts/pr-description.md` + **GitHub PR** |
| 8 | `confluence-agent` | All artifacts + run log | **4 Confluence pages** + **Token Dashboard Artifact URL** |

### Phase Gates

- **Phase 1 (Architecture):** Orchestrator enters Plan mode — user approves approach before execution
- **Phase 4 (Implementation):** Orchestrator enters Plan mode — user approves implementation plan before writing code
- **Phase 5 → Phase 7:** If code review has BLOCKER findings, pipeline loops back to Phase 4 automatically
- **Phase 2 → Phase 1:** If design review returns REWORK REQUIRED, pipeline loops back to Phase 1 with findings

---

## Claude-Specific Capabilities

This pipeline uses features unique to Claude Code CLI that are not available in GitHub Copilot or CodeMie:

### 1. Subagents (`.claude/agents/`)

Each phase is a dedicated agent with YAML frontmatter specifying its model, tools, and role. Agents are invokable by name and can be run independently or chained by the orchestrator.

### 2. Live Artifact Publishing

The verification agent (Phase 6) and confluence agent (Phase 8) publish HTML dashboards as **live `claude.ai` URLs** using the Artifact tool. These links are shareable and viewable in any browser — unlike GHC which produces local HTML files only.

### 3. Hooks via `settings.json`

Two hooks run automatically without any agent code:
- **PostToolUse (Write/Edit):** Every file write appends a timestamped entry to `runs/hook-activity.log`
- **PreToolUse (Bash):** Blocks any `git push` targeting `main` or `master` before the command executes

### 4. Built-in Task Tracking

The orchestrator creates a Task for each phase at run start (via `TaskCreate`). Progress is visible live in the Claude Code task panel — no manual `pipeline-status.md` polling needed.

### 5. Plan Mode

Before Phase 1 (Architecture) and Phase 4 (Implementation), the orchestrator calls `EnterPlanMode` to surface the proposed approach for user approval before any writes occur.

### 6. Cross-Session Memory

After every completed run, the orchestrator writes a project memory entry recording: run ID, story key, Artifact URLs, PR URL, Confluence page titles. Future sessions in this directory recall this context automatically — no re-reading of files needed.

---

## Benefits

| Benefit | Detail |
|---------|--------|
| **Any JIRA story** | Provide any story key at run start — no code changes needed |
| **Fully traceable** | Every requirement traced to source file, test case, and Confluence page |
| **Shareable artifacts** | Traceability report and token dashboard published as live URLs |
| **Self-correcting** | BLOCKER code review findings automatically loop back to implementation |
| **Token-efficient** | Caveman mode reduces orchestration tokens by ~40% |
| **Tamper-proof log** | PostToolUse hook logs every file write independently of agent behaviour |
| **Safety gate** | PreToolUse hook prevents accidental pushes to main/master |
| **No credential leaks** | PATs read from env vars only — never written to disk or committed |
| **Resume-safe** | Resume from any phase using existing pipeline-status.md state |

---

## Known Limitations

| Limitation | Detail | Workaround |
|-----------|--------|-----------|
| **JIRA write not tested end-to-end** | The pipeline reads JIRA but only the requirements-agent fetches story data; no story status transitions | JIRA comment is added in Phase 8 via MCP |
| **Playwright requires network** | `verify-external.py` needs access to `jiraeu.epam.com` — fails behind proxy without VPN | Run without VPN or set `HTTPS_PROXY` |
| **src/ generates documentation artifacts** | Phase 4 produces Python test scripts, not a runnable application | Intentional — story is about documentation sync, not app dev |
| **Confluence plain text only** | The `mcp-atlassian` Confluence tool renders content as plain text; HTML/markdown silently drops | All page content uses plain text with `===` headings |
| **Single branch per story** | Re-running for the same story key on an existing branch requires a force push or branch delete | Delete the branch and re-run, or use a new story key |
| **No parallel phase execution** | Phases run sequentially — parallelism (e.g. Phase 0 + 1 simultaneously) is not implemented | Fork subagent pattern can be added for independent phases |

---

## Configuration

### MCP Servers (`.claude/settings.json`)

| Server | URL | Purpose |
|--------|-----|---------|
| `jira-mcp` | jiraeu.epam.com | Read JIRA stories, add comments |
| `confluence-mcp` | kb.epam.com | Create/update Confluence pages |

### Caveman Mode

Enable by prefixing any invocation with `[CAVEMAN]`. Rules are defined in `caveman-draft.md`. The token efficiency dashboard (Phase 8) shows the per-phase comparison.

### Hooks

Configured in `.claude/settings.json` under `hooks`. Both hooks run automatically — no configuration required beyond the initial settings file.

---

## Project Structure

```
bu-claude-capstone/
├── README.md                          ← This file
├── CLAUDE.md                          ← Auto-loaded project instructions for Claude
├── caveman-draft.md                   ← Token efficiency rules (4 rules)
├── .gitignore
├── .claude/
│   ├── settings.json                  ← MCP servers + PostToolUse/PreToolUse hooks
│   └── agents/
│       ├── orchestrator.md            ← Pipeline coordinator (Tasks, Plan mode, memory)
│       ├── requirements-agent.md      ← Phase 0
│       ├── architecture-agent.md      ← Phase 1
│       ├── design-review-agent.md     ← Phase 2
│       ├── impl-plan-agent.md         ← Phase 3
│       ├── implementation-agent.md    ← Phase 4
│       ├── code-review-agent.md       ← Phase 5
│       ├── verification-agent.md      ← Phase 6 (Artifact publishing)
│       ├── pr-agent.md                ← Phase 7
│       └── confluence-agent.md        ← Phase 8 (Artifact publishing)
├── artifacts/
│   ├── pipeline-status.md             ← Live phase status (reset each run)
│   ├── requirements.md                ← Phase 0 output (generated)
│   ├── architecture.md                ← Phase 1 output (generated)
│   ├── design-review.md               ← Phase 2 output (generated)
│   ├── impl-plan.md                   ← Phase 3 output (generated)
│   ├── code-review.md                 ← Phase 5 output (generated)
│   ├── verification.md                ← Phase 6 output (generated)
│   ├── pr-description.md              ← Phase 7 output (generated)
│   ├── traceability-report.html       ← Phase 6 Artifact (generated + published)
│   └── token-efficiency.html          ← Phase 8 Artifact (generated + published)
├── runs/
│   └── run-YYYYMMDD-HHMMSS.md        ← Immutable timestamped run logs (generated)
├── src/
│   └── test_suite.py                  ← Phase 4 output: generated test cases (generated)
└── tests/
    └── verify-external.py             ← Playwright JIRA screenshot script
```

---

## Comparison with Other Capstone Implementations

| Feature | GHC (Copilot) | CodeMie | **Claude Cap** |
|---------|--------------|---------|----------------|
| Agent format | `.github/agents/*.prompt.md` | 10 platform assistants | `.claude/agents/*.md` |
| Artifact publishing | Local HTML files | Not applicable | **Live claude.ai URLs** |
| Hooks | `.git/hooks/pre-commit` only | Not applicable | **settings.json hooks (any tool/event)** |
| Memory | None | None | **Cross-session project memory** |
| Task tracking | Manual markdown | Platform UI | **Built-in TaskCreate/TaskUpdate** |
| Plan mode | None | None | **EnterPlanMode before key phases** |
| Works offline | Yes (tests) | No | Mostly (tests + file phases) |
| Story scope | EPMCDMETST-71343 | Any (creates its own) | **Any JIRA story key** |
