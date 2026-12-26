# SwagWAF agent instructions

```
# --------------------------------------------------------------------------
# CONFIG:   AGENTS.md
# --------------------------------------------------------------------------
# ABSTRACT: Editor-agnostic project agent entrypoint and workflow.
# CREATED:  261218 BY: Joe Negron - ITAUTO-01
# UPDATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - compact handoffs
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

Human contributors: see the [AGENTS.md FAQ](AGENTS.md-FAQ.md). Agents should skip that human guide unless the task specifically concerns it.

## Authority and source of truth

- The project owner is the final human authority. Collaborate on design, diagnosis, and deliverables; do not treat agent consensus as owner approval.
- This file is the short, actionable entrypoint. Project process and durable decisions live in [`.HANDOFF/`](.HANDOFF/); current priorities live in the [SwagWAF Trestle Board](TRESTLE-BOARD.md).
- Follow [`.HANDOFF/PROTOCOL.md`](.HANDOFF/PROTOCOL.md) and the session contract below. If instructions conflict, stop and surface the conflict; do not silently choose a project decision.
- Keep core handoffs human- and agent-readable: aim for 200–300 lines, put current identity, blockers, decisions, next actions, and links near the top, and preserve older evidence in linked session records rather than discarding it. This is a soft target, not permission to omit requirements or skip linked evidence.

## Sessions and publication

- Name every session `YYMMDD-<STUB>-Title` under `.HANDOFF/SESSIONS/`. Include `README.md`; add `TESTING.md`, `ANALYSIS.md`, `FEEDBACK.md`, or other records when the work needs them.
- DISCOVER, DOCUMENT, DESIGN, and REVIEW sessions are short rounds: wrap and commit locally; do not push until the owner reviews and approves.
- DIAGNOSE and DELIVER sessions are short rounds: wrap and push the scoped work. Device access, security testing, production changes, and deployment still need explicit authorization for their own scope.
- Keep each commit scoped to its session. Never include another contributor's unreviewed working-tree changes.

## Work ownership

- MAC09 owns implementation delivery: code, version session and state updates, tests, and delivery pushes.
- ADM01 owns independent QA: compare delivery against DESIGN, record drift and evidence in a review session, update master handoff documents, and give actionable feedback for the next iteration.
- GPT6 owns independent review of each candidate version and the cheatsheet infographic update.
- The owner may authorize bounded, supervised subagent work, MVx experiments, or xSupervised machine-learning sessions. Record the goal, scope, tools, evidence and stop conditions in the session handoff. Do not imply approval beyond what the owner explicitly authorized.