# Overnight QA/UAT wrap and self-handoff

```
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Close the overnight QA work and bootstrap a separate canary session.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# STATUS:   OVERNIGHT SESSION CLOSED; LIVE ACCEPTANCE BLOCKED
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Wrap validation and preserved test results | [TESTING.md](TESTING.md) |
| Exact-candidate Windows return | [Windows regression](../261228-ADM01-Windows-Regression/README.md) |
| Strengthened canary tests and attempted baseline | [Canary test handback](../261228-ADM01-Canary-Tests/README.md) |
| Complete canary setup, observation contract and cleanup | [Tests README](../../../tests/README.md) |
| Source identity and complete device scope | [MAC09 bootstrap](../261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |
| Current project state | [STATE.md](../../STATE.md) |

## Current facts first

The owner requested a local wrap and self-handoff, not continuation into deployment. The overnight QA/UAT session ends here. This is a local commit on `bugfix/261228-canary-tests`; push, merge, appliance changes and release approval are separate. Historical session statements that the work was uncommitted describe the earlier checkpoints, not this wrap.

| Item | Result |
|---|---|
| Reviewed source base | `a57b50b61f6688ea22a5c69f296c641a0f3b7228`; source/tests originally matched MAC09's tested base except five handoff documents |
| Committed iRule SHA-256 | `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f` |
| Expected marker | `X-SwagWAF-Build: v0.4.1-rc.261224.1` |
| Original complete Windows run | 103 discovered: 97 passed, one failed, five skipped; exit 1. All 79 iRule stub cases passed. |
| Known Windows failure | Snapshot POSIX mode assertion: `0o666` versus `0o600`; effective arbitrary-destination ACL privacy remains unresolved |
| Changed canary tests | Five bounded anonymous-root cases; exact build/body/JSON checks, backend alias proof, LOW-risk SIEM proof, no redirects/retries, at most six requests |
| Focused post-change validation | 18 discovered: 13 passed, zero failed, five live skips; exit 0. Full five-case synthetic flow passes. |
| Actual self-canary attempt | One TLS-verified anonymous GET at 08:38:10 UTC: HTTP 200 without build marker; preflight stopped before test methods, XFF or payloads |
| Existing cache observation | Attached rule lacks marker code although the per-VIP marker record is already `1`; cache is not authoritative live source readback |
| Configuration and publication | No candidate iRule, F5/DG/HA, IIS/authentication or directory configuration changed; no payload, commit to an integration branch, push or merge |

The scoped test edits are intentionally newer than the clean candidate's original full-run record; do not present its 97/1/5 result as a full regression of the changed test package. The wrap changes no implementation or test logic.

## Start the next session here

1. Read this file, [TESTING.md](TESTING.md), the [canary handback](../261228-ADM01-Canary-Tests/README.md) and [test procedure](../../../tests/README.md). Read the current state before touching the deployment path. Do not reopen protected-application login or invent a chat API.
2. Verify the local wrap commit, assigned working tree/branch and clean status. The overnight branch is `bugfix/261228-canary-tests`; do not commit directly to MAIN, DEV, QA or UAT. Use only the named terminal assigned by the owner (`ADM01.QA` for this session); do not infer another terminal is authorized because it exists.
3. Treat deployed-source reconciliation as a new session and a separate operational scope. Present the concrete discrepancy to the owner and obtain direction before any device write. Do not silently upload source, change shared defaults, toggle the already-enabled marker record or switch transport.
4. Once directed, use the complete approved canary checklist: exact candidate/hash and source readback; existing source/attachment/group recovery data; canary/control and HA members; source/window/request limits; effective settings; observer readiness; stop conditions; rollback ownership; readback and cleanup. No automatic config-sync or broad runtime table clear.
5. After exact source reconciliation, run the clean-only preflight first. Only with the correct marker and known anonymous content, confirmed POST behavior, approved tiered fixtures and actual backend/SIEM observations should the remaining bounded cases execute.
6. If any issue occurs, stop and ask the owner for direction. Do not improvise a workaround, treat a skip as a pass or carry ambiguous operations into another session. Record known unfinished work in the new session's handoff.

## Keep separate and visible

- Windows snapshot policy/implementation/assertion and effective-access evidence are still open; do not weaken the test.
- Scoped reset/unblock, control authorization and notifications remain unimplemented; target concurrency, SIEM, HA, rollback and owner visual evidence remain outstanding.
- Numerical performance budget and short throttle were deferred to v0.4.2, not passed.
- Dashboard wiring/local sandbox is a separate requested follow-on; no dashboard, toolkit-library, authentication or directory work was folded into this QA wrap.
- The original checkout's unrelated redaction README and QA/credential artifacts were preserved and excluded. Restricted logs, identities, target details and helper scripts remain outside Git.

## Standing wrap preference

The owner updated Copilot user memories: delineate sessions at clear boundaries, wrap and commit local session changes on the assigned non-integration branch using the agent designation and assigned named terminal, and stop for direction on issues. Separate approval before a local wrap commit is no longer required; push approval remains separate. This supersedes the earlier local-commit hold, not the live-operation boundaries.
