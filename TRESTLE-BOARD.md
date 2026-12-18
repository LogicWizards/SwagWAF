# SwagWAF Trestle Board

```
# --------------------------------------------------------------------------
# NOTES:    TRESTLE-BOARD.md
# ABSTRACT: Active work, ownership, and handoff status for SwagWAF.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - owner clarification
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - MAC-09 critical path
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Project instructions | [AGENTS.md](AGENTS.md) |
| Human guide to agent instructions | [AGENTS.md FAQ](AGENTS.md-FAQ.md) |
| Durable workflow and handoff | [.HANDOFF/PROTOCOL.md](.HANDOFF/PROTOCOL.md) |
| Current technical state and evidence | [.HANDOFF/STATE.md](.HANDOFF/STATE.md) |
| Architecture decisions | [.HANDOFF/DESIGN.md](.HANDOFF/DESIGN.md) |
| Current requirements | [.HANDOFF/SPEC-v0.4.x.md](.HANDOFF/SPEC-v0.4.x.md) |

## Authority and working agreement

The project owner is the final authority. Collaborate on design, diagnosis, and deliverables; agent consensus does not replace owner decisions. Use dated sessions under `.HANDOFF/SESSIONS/` named `YYMMDD-<STUB>-Title`, with a `README.md` and any necessary evidence documents.

| Role | Responsibility |
|---|---|
| MAC09 | Own implementation, version/session/state updates, tests, and delivery pushes |
| ADM01 | Independently QA delivery, identify design drift, update master handoffs, and give next-iteration feedback |
| GPT6 | Independently review candidate versions and update the cheatsheet infographic |
| Owner | Approve decisions, scope, and separately gated device, security, production, or deployment activity |

DISCOVER, DOCUMENT, DESIGN, and REVIEW sessions wrap and commit locally; do not push until owner review and approval. DIAGNOSE and DELIVER sessions wrap and push their scoped work. Subagents, supervised machine-learning work, and MVx experiments require explicit approval for their goal and scope.

## Active work

### v0.4.1 delivery and independent QA

**Status:** Not accepted for release or deployment. The independently tested candidate `85b1c35de6da2e074a5be7291435e215052292c2` passed verify-only compilation on the QA standby with controls. Full PyST regression was not green: 59 passed, one failed on the Windows snapshot-permission assertion, and five post-deploy cases were skipped. No deployment, runtime traffic test, SIEM verification, or release acceptance is implied.

**MAC-09 critical path:** Follow the [ADM01 expedited feedback](.HANDOFF/SESSIONS/261218-ADM01-MAC09-Critical-Path/FEEDBACK.md): reconcile the owner-reported healthy live apps with the exact deployed source hash; resolve the Windows snapshot ACL regression without weakening the security assertion; implement and verify the accepted timer/reset behavior; then run the full suite against the exact candidate. The existing [QA handoff](.HANDOFF/SESSIONS/261218-qa-handoff-processing/README.md) and [acceptance matrix](.HANDOFF/ACCEPTANCE-v0.4.x.md) remain authoritative. The Gist bridge is paused and is not v0.4.1 scope.

### Proposed age-encrypted Gist bridge design

**Status:** The owner clarified the target as 1:1 or one-to-many encrypted inter-host messages, initially simple status notices and references, shown in a scrollable toolkit-dashboard feed with a detail modal. The existing draft is incomplete. Clarify delivery guarantees, payload classification, dashboard decryption placement, and whether any explicit action is exposed before revising it. The design-motion session is [261218-ADM01-Age-Encrypted-Gist-Bridge-Design](.HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/README.md).

**Boundary:** No prototype, key generation or distribution, GitHub API calls, Gist creation or modification, operational messages, automation, or deployment is authorized. A GitHub “secret” Gist is unlisted, not private. Encryption with age alone does not authenticate the sender or prevent replay.

**Decision requested:** Clarify whether the service may be best-effort store-and-forward or needs queue-like durability, ordering, acknowledgements, and retries; decide where dashboard decryption occurs and whether the modal is display-only or has a separately confirmed action. Revisit the [draft design specification](.HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/DESIGN-SPEC-DRAFT.md) after those decisions.
