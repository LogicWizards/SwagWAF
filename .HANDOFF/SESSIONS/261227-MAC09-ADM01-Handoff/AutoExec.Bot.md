# AutoExec: ADM01 SwagWAF v0.4.1 regression

```
# --------------------------------------------------------------------------
# NOTES:    AutoExec.Bot.md
# --------------------------------------------------------------------------
# ABSTRACT: Warm- and cold-start instructions for the ADM01 regression.
# CREATED:  261227 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF
# UPDATED:  261227 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - current tester bootstrap
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Start here

This handoff is not authorization for device access, production changes, security tests or traffic. Obtain the owner's explicit scope first; never request secrets in chat. Preserve existing local work and use your own authorized terminal.

| Item | Identity or status |
|---|---|
| Tested commit | `486d1840a05b8181dfcf0731081c177bc23be937`; local macOS regression: 98 passed, zero failed, five skipped. |
| Verified published base | Remote `dev` at `8ac95c52fe0f9100ea2b0b94b7305a5b8b282d33` had the same complete tracked tree as the tested commit. This handoff may be published in a later documentation-only commit. |
| Source SHA-256 | `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`, calculated from committed `src/iRule-SwagWAF.tcl` bytes. |
| Revision and opt-in marker | `0.4.1-rc.261224.1`; `X-SwagWAF-Build: v0.4.1-rc.261224.1`. |
| Policy | `WARN_ONLY` is selected; broader `LOCAL_ONLY` and `GLOBAL` tests need explicit scope. |
| Acceptance | Not code-complete or accepted. Control/reset, authorization and notifications remain open, along with independent review, Windows ACL, target, SIEM, HA, rollback, AS-BUILT and owner-approved visual evidence. |

## Read and execute in order

1. Read this file, [README.md](README.md) and [TESTING.md](TESTING.md). Fetch `dev` into a clean, isolated checkout and record its full commit. Compare its tracked changes to `486d184` with `git diff --name-only 486d184 HEAD`: only reviewed handoff/documentation changes may differ. If code, tests, configuration or unexplained files differ, stop and obtain a newly identified candidate rather than assuming equivalence. Verify the committed iRule SHA-256 above and revision/marker; stop on mismatch.
2. Read the [acceptance-to-evidence matrix](../../ACCEPTANCE-v0.4.x.md), then the [device testing and AS-BUILT checklist](../../../docs/testing-v04-device.md). The [261224 manual cases](../261224-MAC09-Merge-Reconciliation/AutoExec.Bot.md#manual-device-cases-separate-production-scope-required) provide detailed observations and rollback steps, but that historical file's candidate identity and unpublished-branch claims are superseded by this session. Do not silently drop open requirements.
3. Independently run the full offline suite with device switches unset. Record the exact commit, OS, Python, Tcl, PyST version and path, command, discovered IDs, counts, exit status and evidence. Investigate the prior Windows snapshot assertion and effective ACL using an approved safe temporary path; do not weaken the assertion or infer arbitrary-path security from POSIX bits. Arrange independent candidate and visual review.
4. Assess the five skipped [legacy post-deploy cases](../../../tests/python/test_post_deploy.py). They send POST requests to `/v1/chat/completions`; a working IIS `GET /` does not prove that path is suitable. The medium-risk case additionally depends on an optional pattern data group. Determine each case's applicability with the owner, and run it or agree an equivalent only within approved scope. Record unsupported cases as BLOCKED, not PASS; these five do not cover the full device plan.
5. Before any live action obtain one approved checklist covering change reference, candidate, HA members, canary and control VIPs, synthetic source, request limits, participants, settings, monitoring, stop limits, rollback owner, original source and attachments, group snapshots or confirmed absence, restore verification and cleanup. Preview, approve and read back the exact diff. A production canary is the selected path; no separate dark launch is required.
6. Under that scope, perform applicable [device cases](../../../docs/testing-v04-device.md#test-evidence-and-verdicts), including exact-source compile/readback and opt-in marker, baseline/control, existing-block discovery, fixed expiry and remaining retry headers, invalid inventory, identity, backend/SIEM correlation, concurrency, HA and rollback. Exercise other cross-VIP preferences only if explicitly approved. Stop on identity mismatch, unexpected control effects, double enforcement, lost correlation or ambiguous writes; reconcile by readback, not blind retries.
7. Restore and verify saved source, attachments, groups and settings on both HA members; remove approved temporary fixtures and privileges. Runtime counters are not restored by configuration snapshots. Record residual state, owner sign-off and completed AS-BUILT.

## Return to MAC09 and owner

Return one table per criterion: **PASS / FAIL / BLOCKED**, candidate commit and source hash, procedure or command, scope and approver where applicable, expected and actual result, evidence reference, findings and disposition. Include Windows ACL results, the five skips and their applicability, untested cases, independent review, SIEM/HA, rollback and cleanup. Explicitly identify unimplemented control/reset and notification work and the visual gate. No skip, older candidate result or anonymous baseline is release acceptance.
