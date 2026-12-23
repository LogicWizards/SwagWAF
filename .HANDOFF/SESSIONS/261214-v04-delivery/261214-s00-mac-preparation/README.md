# Session: v0.4.x Mac preparation

```text
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Local branch, accepted decisions, and offline baseline checkpoint.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Situation

The owner needs an approved QA candidate urgently. A limited candidate scope
was proposed but not approved in this checkpoint. The full acceptance contract
remains open; no deployment or device query was authorized here.

## Background

The Mac clone was clean on `dev` at `f3251ff`. Both specified handoff commits
were present locally, and a local remote-tracking ref contained their descendant
`b46b5b3`. With owner approval, the local feature branch was created at
`b46b5b3`. The live remote was not queried.

The owner reports v0.3.8 on QA and PROD. The deployed source was not retrieved
or compared with the repository. No iRule or device policy was changed.

## Assessment

Accepted data-group, timing, shared-egress, and expiry decisions were recorded
in [DESIGN](../../../DESIGN.md) and [SPEC-v0.4.x](../../../SPEC-v0.4.x.md).
The `max_requests` ceiling remains deferred pending authorized measurements.
Source-policy representation, legacy-state migration, freshness, block expiry,
identity trust, and other specification choices remain unresolved.

An offline PyST baseline used Python 3.14.3 and PyST 0.1.4 with security-test
environment switches unset. Ten tests were discovered: five parser tests passed,
and five post-deploy tests were skipped. Exit status was 0. No device,
integration, compilation, backend, SIEM, HA, rollback, or performance evidence
was established. The exact local command and test IDs were retained in the
session workspace outside the repository.

## Recommendation

Continue the smallest approved vertical slice without inventing policy choices.
Resolve blockers with the owner when necessary. Confirm the QA target, source,
window, SIEM markers, and explicit authorization before any device or network
security test. Neither the desired date nor an environment switch is approval.
