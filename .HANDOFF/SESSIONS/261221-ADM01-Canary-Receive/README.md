# ADM01: canary receipt and Windows findings

```text
# --------------------------------------------------------------------------
# NOTES:    261221-ADM01-Canary-Receive/README.md
# ABSTRACT: Independent source receipt, offline results and device blockers.
# CREATED:  261221 BY: Joe Negron - LogicWizards
# STATUS:   OFFLINE REVIEW COMPLETE; DEVICE ACCEPTANCE BLOCKED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Delivery instructions | [MAC-09 canary handback](../261222-MAC09-Canary/README.md) |
| Independent validation | [TESTING.md](TESTING.md) |
| Current status | [STATE.md](../../STATE.md) |
| Acceptance gates | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |

## Candidate received

Fetched delivery tip `00ddf0c` into a separate clean worktree. Its source and tests have no differences from requested source commit `d47507b5ebfa13063d3b6b356f731560a2c8d762`. LF-normalized source SHA-256 matches `fdcc3d92db4c7f575c58e2d5176be13d0bb5187a43953b4108074933ecc2589b`. Expected marker is `X-SwagWAF-Build: v0.4.1-qa-261221-01`; only the isolated VIP settings group's `canary_build_header=1` opts in.

The delivery delta from `08aac8a` is the marker and its three regressions plus documentation. It does not complete the previously reported reset/control, notifications, pre-existing-block discovery or data-group pre-write HA guard work. This is a limited canary checkpoint, not a code-complete release.

## Per-case handback

| Case | Verdict | Evidence and boundary |
|---|---|---|
| Candidate source identity | PASS | Requested commit is in fetched delivery ancestry; source/tests unchanged at documentation tip; LF hash matches |
| Marker offline behavior | PASS | All 60 iRule Tcl-stub tests pass, including opt-in isolation, duplicate replacement, invalid value and per-request changes |
| Full Windows suite | FAIL | 84 discovered: 78 passed, one failed, five skipped; snapshot POSIX-mode assertion fails |
| Windows synthetic snapshot DACL | PASS, limited | In a temporary-directory fixture, snapshot mode is `0o666` but parent and snapshot directory have protected DACLs; no file/directory ACEs for Everyone, Authenticated Users or Builtin Users. This is not complete effective-access proof or validation of an arbitrary operator-supplied directory |
| Final delivery documentation redactor | PASS, limited | All four complete changed documents report zero replacements; IPv4-oriented rules are not a comprehensive privacy scan |
| Anonymous current VIP baseline | PASS, limited | One benign marked GET returns HTTP 200; certificate verification bypass used, so trust not validated |
| Deployed candidate and marker | BLOCKED | Latest collector snapshot lacks both marker literal and canary setting in the attached source; response has no marker. Missing marker alone would not prove old source because opt-in may be disabled |
| Device timers and retry headers | BLOCKED | Exact candidate deployment/readback, fixtures, source identity and active-test coordination not established |
| Cross-VIP warnings | BLOCKED | Same prerequisites plus second isolated VIP and explicit fixture/test authorization |
| Device rollback and cleanup | BLOCKED / not exercised | ADM01 made no device or IIS changes. Operator snapshot, recovery and cleanup evidence required before active testing |

## Consolidated next operator actions

### Subsequent marker setup and evidence gap, 261221 23:33

Owner reports copying the source. The next benign VIP request returned HTTP 200 without a marker, which is expected until opt-in. Latest collection omitted production RH due to indexing failures, so that snapshot cannot establish the current source or data-group state. Do not interpret missing collected objects as absent device configuration. Use the candidate marker plus operator source/group readback; collection repair is separate from the HTTP baseline.

The opt-in belongs in the dedicated VIP's String data group as record name `canary_build_header`, value `1`, not in the iRule source or shared defaults. Preserve prior records/state for rollback.

At 23:39 owner reports group creation complete. A benign GET returned 200 with zero build markers. The 23:35 collector again includes production RH but the attached source lacks marker code; that snapshot predates group creation. Direct local source comparison confirms the original dirty checkout has no marker code, while the frozen candidate does. The next action is exact candidate source replacement/readback on the dedicated rule, not further data-group edits or enforcement testing.

During coordinated tests, collect answers for fixed block expiry versus retry renewal, header/body remaining-time agreement, selected client and backend aliases, shared/default and per-VIP settings, warning behavior and restore correctness. Separate actual device/SIEM evidence from hypotheses. Two isolated VIPs are needed for cross-VIP answers; untouched pre-existing blocks need a separate approved case. Unimplemented reset/control and notifications remain implementation/contract blockers, not questions traffic tests can resolve.

1. Use the frozen source above, not the original dirty experimental checkout. Before changing the dedicated canary, record and preserve existing source, attachment/order and per-VIP settings, agree rollback and HA implications, then compile/load and read back exact source. Preserve the control VIP and shared policy.
2. In only the canary's partition-qualified `<VIP>_DG` string group, preserve existing records and enable `canary_build_header=1`; creation of an absent group needs explicit approval. Return source/attachment/group readback. A benign baseline can then verify exactly one expected marker.
3. Confirm once the approved test source, request counts, bounded timer fixture, window, monitoring, second VIP if applicable, stop conditions and rollback operator. Then execute the MAC-09 handback's timer/retry and warning cases and return actual device/SIEM evidence. No burst or payload test was performed during receipt.

Keep Windows snapshot hardening separate from marker deployment. Do not weaken the failing test or infer POSIX permissions from the Windows mode bits. A Temp-based protected fixture does not establish that snapshots in every configurable destination are private.
