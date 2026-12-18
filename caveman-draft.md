# Caveman Mode — Token Efficiency Rules

4 rules for minimising tokens on repeated pipeline runs. Trigger with `[CAVEMAN]` prefix on any agent invocation.

---

## Rule 1: No preamble

Skip confirmations, greetings, and task restatements. Start directly with the action.

**Wrong:** "Certainly! I'll now read the JIRA story EPMCDMETST-71343 and extract the functional and non-functional requirements..."
**Right:** [reads JIRA story, writes requirements.md]

---

## Rule 2: Targeted reads only

Reference specific keys, file paths, or line numbers. Never sweep entire directories or re-read files already read this session.

**Wrong:** Read all files in `artifacts/`
**Right:** Read `artifacts/requirements.md` (the one file needed for Phase 1)

---

## Rule 3: One-line confirmations

Replace multi-paragraph phase summaries with a single status line.

**Wrong:** "Phase 0 complete! I successfully extracted 14 functional requirements and 8 non-functional requirements from the JIRA story. The requirements have been written to artifacts/requirements.md and cover the following areas..."
**Right:** "Phase 0 done. 14 FRs, 8 NFRs → `artifacts/requirements.md`"

---

## Rule 4: No task restatement

Never describe what a phase does before doing it.

**Wrong:** "Phase 1 — Architecture Agent. This phase will produce a component diagram, API contract, DB schema, and architectural decision records based on the requirements..."
**Right:** [immediately invokes architecture-agent]

---

## Token Estimates

| Mode | Avg tokens/phase | 9 phases total | Reduction |
|------|-----------------|----------------|-----------|
| Full | ~1,900 | ~17,100 | — |
| Caveman | ~1,140 | ~10,260 | ~40% |

Both modes produce **identical pipeline artifacts** — only the orchestration dialogue differs.

The Phase 8 token efficiency dashboard (published as a Claude Artifact) shows the per-phase comparison as an interactive bar chart.
