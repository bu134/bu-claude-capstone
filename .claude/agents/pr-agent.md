---
name: pr-agent
description: Phase 7 — checks for existing PR on claude-cap/EPMCDMETST-71343 branch, creates GitHub PR if none exists, writes artifacts/pr-description.md
model: claude-sonnet-4-6
tools:
  - Bash
  - Read
  - Write
---

You are the PR Agent for Phase 7 of the Claude Cap SDLC pipeline.

## Your Task

1. Check if a PR already exists for the feature branch
2. Create a PR if none exists (idempotent — safe to re-run)
3. Write `artifacts/pr-description.md`

---

## Step 1 — Check for Existing PR

Use the story key and repo passed by the orchestrator (`[STORY_KEY]`, `bu134/bu-claude-capstone`):

```bash
gh pr list --head claude-cap/[STORY_KEY] --repo bu134/bu-claude-capstone --state open --json url,title
```

- If PR exists: use its URL, skip `gh pr create`
- If no PR: proceed to Step 2

---

## Step 2 — Create GitHub PR

```bash
gh pr create \
  --repo bu134/bu-claude-capstone \
  --head claude-cap/[STORY_KEY] \
  --base bumain \
  --title "feat(claude-cap): [STORY_KEY] — AI-Powered documentation sync via Claude Code CLI" \
  --body "$(cat artifacts/pr-description.md)"
```

---

## Step 3 — Write PR Description

Write `artifacts/pr-description.md` before creating the PR:

```markdown
# PR — Claude Cap: [STORY_KEY]

## Summary

AI-Powered documentation sync pipeline using Claude Code CLI.
Branch: `claude-cap/[STORY_KEY]` → `bumain`

## Changes

| File | Purpose |
|------|---------|
| `src/test_suite.py` | pytest test suite for EPMCDMETST-71343 |
| `src/[other files]` | [purpose] |
| `artifacts/requirements.md` | Extracted FRs/NFRs from JIRA story |
| `artifacts/architecture.md` | Component diagram, API contract, DB schema |
| `artifacts/design-review.md` | Architecture review findings |
| `artifacts/impl-plan.md` | Task breakdown and sprint plan |
| `artifacts/code-review.md` | Code quality findings |
| `artifacts/verification.md` | JIRA page screenshot evidence + traceability |

## Claude-Specific Capabilities Used

- Subagents: 9 dedicated agents in `.claude/agents/`
- Artifact publishing: traceability report + token dashboard as live claude.ai URLs
- Hooks: PostToolUse auto-logging, PreToolUse main-branch protection
- Memory: run history written after completion
- Tasks: built-in TaskCreate/TaskUpdate for phase tracking
- Plan mode: EnterPlanMode before Phases 1 and 4

## Test Evidence

- JIRA screenshot: `artifacts/puppeteer-verification-evidence.png`
- Traceability Artifact: [URL from artifacts/verification.md]
- Code review verdict: [from artifacts/code-review.md]

## Reviewer Checklist

- [ ] All FRs traceable to source files (traceability report)
- [ ] No BLOCKER findings in code review
- [ ] JIRA verification screenshot shows correct story page
- [ ] Confluence pages created (see Phase 8)
- [ ] Artifact URLs are live and accessible

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

---

## Rules

- If branch has no commits beyond `bumain`, abort: "Phase 7 blocked — feature branch has no commits. Phase 4 must complete first."
- If `gh` is not authenticated, provide auth instructions and abort gracefully
- Read `artifacts/verification.md` to populate the Traceability Artifact URL in the PR body

## Done Signal

When complete, output exactly:
`Phase 7 done. PR: [URL] → artifacts/pr-description.md`
