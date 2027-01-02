# SwagWAF Trestleboard

```
# --------------------------------------------------------------------------
# NOTES:    TRESTLEBOARD.md
# --------------------------------------------------------------------------
# ABSTRACT: Active work, ownership, and handoff status for SwagWAF; history lives in .HANDOFF.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  270102 BY: Joe Negron - LogicWizards - REST Apply/Restore
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA
# VERSION:  0.4.1-rc.261231.1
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
## 2027-01-01T02:57:40Z | SwagWAF | Canary live on `0.4.1-rc.261231.1`, all live cases pass
**Agent:** JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA | **Status:** Deployed, config-synced, 5/5 live PASS; source uncommitted on `dev` for owner review

- Tiered pattern DG (68 records) is live. Fix: the DG is now resolved per request, not gated once in `RULE_INIT`, which never re-ran after the late DG deploy. New rule `iRule-SwagWAF_rc261231_1` read back at SHA-256 `6fd53a69…`; only the canary attachment changed; `In Sync` at 02:51:46Z.
- Live: clean, client-XFF, LOW, MEDIUM 400 and HIGH 403 all PASS. IIS site `default` gained the custom log fields `X-Forward-For` and `X-Custom-XFF` for the XFF evidence (rollback in STATE).
- After a soak, delete the unattached `iRule-SwagWAF_rc261230_1`.
- [Testing](.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary) · [State](.HANDOFF/STATE.md) · [Delivery AutoExec](.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/AutoExec.Bot.md)

<a id="windows-snapshot-fix"></a>
## 2026-12-30T12:57:51Z | SwagWAF | Windows snapshot ACL fix
**Agent:** JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA | **Status:** Offline pass; uncommitted on `dev` for owner review

- A protected Windows ACL replaces the POSIX-mode assumption; broad existing snapshot directories are rejected before mutation. Offline suite: 114 passed, 0 failed, five live skips.
- Effective-access and trusted-parent race limits remain. [Handoff](.HANDOFF/SESSIONS/261230-ADM01-Windows-Snapshot-Fix/README.md) · [Testing](.HANDOFF/SESSIONS/261230-ADM01-Windows-Snapshot-Fix/TESTING.md)

<a id="open-gates"></a>
## 2027-01-02T10:55:00Z | SwagWAF | Open gates and owner decisions
**Agent:** JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA | **Status:** REST writer built and tested offline; ready for owner review in `SwagWAF` and `a2m8-f5`

- The CLI now defaults to iControl REST with Apply/Restore enabled; SSH writes stay disabled. Toolkit 46/46, CLI 8/8, read-only canary `Discover` matches the pinned rule hash. [Testing](.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary)
- Owner: commit and push `a2m8-f5` (`techdebt/261229-Liberate-Libs-v0.4`) so MAC09 can build, then commit SwagWAF `dev`; `UAT` is 2 behind before these changes.
- Owner decision: a live Apply then Restore drill on the canary VIP, which changes its attachment twice and needs a config-sync.
- Both extra worktrees are folded back. The `automation\F5` checkout still holds uncommitted owner work and an unmerged `feature/261229-ssh-object-deployment` branch.
- Release gates: source rights/disclosure, AutoDoc, consumer discovery, target interoperability, Windows snapshot effective access, live recovery and full acceptance. [Acceptance matrix](.HANDOFF/ACCEPTANCE-v0.4.x.md)
- Age-encrypted Gist bridge: owner decisions on delivery guarantees and dashboard decryption placement. [Design session](.HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/README.md)
