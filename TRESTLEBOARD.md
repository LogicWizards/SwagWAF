# SwagWAF Trestleboard

```
# --------------------------------------------------------------------------
# NOTES:    TRESTLEBOARD.md
# --------------------------------------------------------------------------
# ABSTRACT: Active work, ownership, and handoff status for SwagWAF; history lives in .HANDOFF.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards - board format cleanup
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA
# VERSION:  0.4.1-rc.261230.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

| Relation | Document |
|---|---|
| Workspace board | [PROJECTS Trestleboard](https://github.com/wwwizards/PROJECTS/blob/main/TRESTLEBOARD.md) (to-be) |
| Project instructions | [AGENTS.md](AGENTS.md) · [FAQ](AGENTS.md-FAQ.md) |
| Workflow and handoff protocol | [.HANDOFF/PROTOCOL.md](.HANDOFF/PROTOCOL.md) |
| Current technical state and evidence | [.HANDOFF/STATE.md](.HANDOFF/STATE.md) |
| Decisions and requirements | [.HANDOFF/DESIGN.md](.HANDOFF/DESIGN.md) · [.HANDOFF/SPEC-v0.4.x.md](.HANDOFF/SPEC-v0.4.x.md) |
| Completed sessions | [.HANDOFF/SESSIONS/](.HANDOFF/SESSIONS/) |

| Role | Responsibility |
|---|---|
| Owner | Final authority; approves scope, commits, pushes and device changes |
| MAC09 | Implementation, version/state updates, tests and delivery pushes |
| ADM01 | Independent QA, design-drift review, master handoffs and feedback |
| GPT6 | Independent candidate review and cheatsheet infographic |

Work in the single `SwagWAF` checkout on `dev`; `UAT` is cut from `dev` for point-in-time versions. Sessions live under `.HANDOFF/SESSIONS/YYMMDD-<STUB>-Title` with a README and TESTING.md.

<a id="canary-live"></a>
## 2026-12-30T12:35:49Z | SwagWAF | Canary live on `0.4.1-rc.261230.1`
**Agent:** JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA | **Status:** Deployed, live-tested, config-synced; source uncommitted on `dev` for owner review

- Owner-approved one-VIP cutover over iControl REST with the vault password credential. New rule `iRule-SwagWAF_rc261230_1` read back at SHA-256 `a1f4c38c…`; only the canary attachment changed; cluster `In Sync` afterward.
- Live: clean GET 200 with one `v0.4.1-rc.261230.1` marker; HIGH POST rejected at the F5 with the documented static-fallback 400. XFF, LOW and MEDIUM need a backend W3C export, SIEM export and the tiered pattern DG.
- [Testing](.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary) · [State](.HANDOFF/STATE.md) · [Delivery AutoExec](.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/AutoExec.Bot.md)

<a id="windows-snapshot-fix"></a>
## 2026-12-30T12:57:51Z | SwagWAF | Windows snapshot ACL fix
**Agent:** JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA | **Status:** Offline pass; uncommitted on `dev` for owner review

- A protected Windows ACL replaces the POSIX-mode assumption; broad existing snapshot directories are rejected before mutation. Offline suite: 114 passed, 0 failed, five live skips.
- Effective-access and trusted-parent race limits remain. [Handoff](.HANDOFF/SESSIONS/261230-ADM01-Windows-Snapshot-Fix/README.md) · [Testing](.HANDOFF/SESSIONS/261230-ADM01-Windows-Snapshot-Fix/TESTING.md)

<a id="open-gates"></a>
## 2026-12-30T19:20:00Z | SwagWAF | Open gates and owner decisions
**Agent:** JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA | **Status:** Open; `dev` working tree passed pre-commit gates and is ready for owner review

- Pre-commit gate 19:20Z: PyST 116 passed, 0 failed, 5 live skips; PSST 8/8; headers and `git diff --check` clean. [Testing](.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary)
- Commit the canary source, test fix and snapshot fix to `dev`, then repin the [standalone CLI](deploy/README.md) to the committed candidate and productize its REST writer; Apply/Restore stay disabled until then.
- Fold the A2M8-F5 library pin back to the primary `a2m8-f5` checkout and remove its extra worktree.
- Release gates: source rights/disclosure, AutoDoc, consumer discovery, target interoperability, Windows snapshot effective access, live recovery and full acceptance. [Acceptance matrix](.HANDOFF/ACCEPTANCE-v0.4.x.md)
- Age-encrypted Gist bridge: owner decisions on delivery guarantees and dashboard decryption placement. [Design session](.HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/README.md)
