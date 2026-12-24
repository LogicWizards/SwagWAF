# MAC-09 iRule timer correction

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261218-MAC09-iRule-Timers/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Implement locally approved fixed timer behavior for v0.4.1.
# CREATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261219 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Situation

The [MAC-09 critical-path feedback](https://github.com/LogicWizards/SwagWAF/blob/00a8acd/.HANDOFF/SESSIONS/261218-ADM01-MAC09-Critical-Path/FEEDBACK.md) ranks timer behavior after the snapshot-permission issue. The owner directed focus on iRule issues and left Windows snapshot concerns to Windows agents. The owner-approved timer requirements are fixed block expiry, a fixed violation window starting at the first violation, and actual remaining retry intervals.

## Initial timer and warning implementation

The iRule now creates violation and block entries with `table add`, setting both timeout and lifetime so later increments or block paths do not restart the fixed interval. F5 documents `table add` as equivalent to `table set -excl`; it does not list `-excl` as an option for `table add`. Violation increments use `table incr -notouch`. Rate-limited 429 responses calculate remaining milliseconds from the oldest active request timestamp, round up to seconds, and return that value in JSON `retry_after` and the `Retry-After` header. Active block responses return the remaining block timeout in both places.

The owner initially selected a diagnostic-only warning for overlapping blocks on different VIPs. The local candidate indexes blocked VIPs by client and logs `SWAGWAF|MULTI_VIP_BLOCK_WARNING` with both VIPs and `WARNING: Potential Target` to `local0`. Warnings for the same client, VIP pair and preference are limited to one per 60 seconds. Existing blocks enter the index when the updated rule sees a blocked retry; blocks that have not been observed by the updated rule cannot yet be correlated. The index is not a reset selector and cannot establish historical or cross-device completeness. The later preference decision below supersedes the diagnostic-only scope.

## Cross-VIP preference decision

The owner selected shared and per-VIP `cross_vip_action` settings: `WARN_ONLY` by default, `LOCAL_ONLY`, and `GLOBAL`. WARN_ONLY preserves current local enforcement. GLOBAL is created by a GLOBAL-configured detecting VIP only after overlapping blocks are observed; it applies to subsequent requests on participating VIPs, including VIPs with a different preference, while honoring the destination's trusted-source and rate-observe exceptions. The global entry uses the detecting VIP's remaining fixed block interval and is not renewed; preference and action are logged. This neither clears existing state nor implements administrative reset. The owner asked about CAPTCHA feasibility, but no provider or implementation was approved.

## Independent warning review

The read-only warning review identified an open detection gap: an active block created before the updated rule is observed on VIP A is invisible to the index if the same client becomes blocked on VIP B before retrying VIP A. This is not a proven complete cross-VIP inventory, and the warning must not be used as evidence that no other VIP is affected. A follow-up review of the preference implementation found no new high-confidence defects and confirmed that gap may delay GLOBAL activation. A way to discover untouched pre-existing blocks remains unresolved; target compile, concurrency, mirroring, log volume and runtime behavior are also unverified. Final-candidate independent review remains required.

## 261219 development checkpoint preparation

A read-only pre-wrap review of the timer and cross-VIP source and focused tests found no additional high-confidence defects beyond the documented pre-existing-block discovery gap. The full local suite reran with 76 passes and five device-dependent skips; see [TESTING.md](TESTING.md) for the source hash and evidence boundary. After checkpoint preparation, the owner requested commit and push of the handoff. This is a development checkpoint, not a code-complete tester handback, deployment approval or v0.4.1 acceptance.

## Boundaries and next actions

- At checkpoint preparation the change was local and uncommitted on `feature/v0.4-policy-control`; verify actual publication using Git. No target interaction was performed.
- The previous compile and Windows regression results apply to the prior source, not this working-tree candidate.
- The current source has focused Tcl-stub coverage only. BIG-IP compile, real table semantics, concurrency, mirroring and runtime expiry still require separately authorized target validation.
- The available history identifies the QA candidate hash but not the exact rule reportedly serving live applications.
- The scoped unblock/reset bridge is not part of this source change. IP-only cross-VIP reset semantics remain undecided.
- Windows snapshot access is not changed here; the owner assigned Windows issues to Windows agents.

See [TESTING.md](TESTING.md) for the exact local command and result.
