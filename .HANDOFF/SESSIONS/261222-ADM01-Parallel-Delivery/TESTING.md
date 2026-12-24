# Parallel-delivery packet validation

```text
# ABSTRACT: Evidence for this instruction packet, not a new policy test run.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# ARCHITECT: Joe Negron
# TECHLEAD:  Joe Negron
# VERSION:  0.1.0
```

## Relations

| Relation | Document |
|---|---|
| Instructions | [README](README.md) |
| Existing exact-candidate evidence | [Independent Windows run](../261221-ADM01-Canary-Receive/TESTING.md) |

Packet checked against the received candidate handback, independent receipt, acceptance matrix and current policy decisions. Source/test files have not been changed by preparing it. Document validation and any new regression run are recorded after execution; existing counts are explicitly attributed rather than claimed as a fresh run.

This file records packet validation, not recipient receipt. Branch publication status is reported in the enclosing state/handoff; no recipient receipt or execution is inferred. No endpoint, credentials, DNS, directory service, device or external notification channel was accessed.

Final packet checks: metadata, soft wrapping and relative file links passed; both complete packet documents passed the existing public-document redactor rules with zero replacements. This is a limited configured scan, not comprehensive disclosure proof. The broader fourteen-document planning/continuation check also passed; no recipient receipt is implied.

## Fresh policy regression, 261222 09:29 local

Source/tests remain unchanged from `d47507b5ebfa13063d3b6b356f731560a2c8d762`; the frozen source/hash/revision/marker was also checked by reading the actual Git blob. On Windows Python 3.14.11 with Tcl available, ran the registered external PyST 0.1.4 runner using `python -B <ipscan-root>\pyst.py --no-spinner` from this worktree. `SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS` and `PYST_MODE` were unset; bytecode disabled. Process environment restored afterwards.

**84 discovered, 78 passed, one failed, five skipped, exit 1.** The same snapshot POSIX-mode assertion remains (`438 != 384`); no assertion was weakened and no snapshot fix is claimed. Five device-dependent skips are not passes. This rerun reproduces the known Windows baseline and does not establish a green release. Device acceptance remains BLOCKED.
