# Shared F5 core integration

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Use the toolkit-owned F5 object core in the standalone package.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS: OFFLINE ONLY; LIVE MUTATION DISABLED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current state | [STATE.md](../../STATE.md) |
| Standalone bundle and limitations | [Deployment README](../../../deploy/README.md) |
| Offline verification | [TESTING.md](TESTING.md) |
| Coordination handoff | [Design session](../261229-ADM01-Coordination-Design/README.md) |
| Shared toolkit source | [A2M8-F5 promotion](https://github.com/LogicWizards/a2m8-f5/blob/08b11567ffdef3c12cfc80f6bb447bda72038656/.HANDOFF/SESSIONS/261229-ADM01-F5Core-Promotion/README.md) (to-be: local commit not pushed) |

## Situation and background

The owner designated A2M8-F5 as the intended home for common F5 libraries, with BigIPReport tooling, SwagWAF dashboard and F5 DNS dashboard as future consumers. SwagWAF owns its product CLI and mappings; the shared core lives in the toolkit. This session changes the standalone bundle's existing dependency pin, not the dashboard simulation or its input format.

The A2M8-F5 feature worktree locally committed the existing 20 object and SSH functions at `dd7024296c6eb541229e904eadb56e41bcd00c8d`, followed by a verifier-header correction at `08b11567ffdef3c12cfc80f6bb447bda72038656`. The latter object-library Git blob SHA-256 is `0f1512d5b4ff667f20b1c648170a75a59ab91d0c4854c1396fb29fc61d5f28a7`. The builder reads that committed blob, verifies the digest and bundles it with the CLI; it does not depend on a toolkit checkout after packaging. The previous ADO implementation remains untouched as historical source for other callers, not another maintained SwagWAF bundle.

## Assessment

The generic synthetic PSST suite passed 24/24. SwagWAF's package and candidate-bound planning suite passed 7/7 against the toolkit commit, including the manifest pin, preserved records and explicit disabled live-write paths. All 20 source function bodies matched their prior implementation after newline normalization, and their new metadata blocks passed a structural check. Actual AutoDoc consumption remains unverified.

The promoted core is not a replacement for the complete older F5 API library. The toolkit's original main worktree contains separate uncommitted changes to reconcile before integration. No toolchain or dashboard was relocated. A source-rights, license and disclosure review is required before publication; both new feature branches are local and unpublished.

No credential, LDAP/AD, device, IIS, network traffic, push, merge, sync or live acceptance occurred. Apply and Restore remain disabled even with the experimental switch. Authoritative consumer discovery, TMSH interoperability, HA, effective checkpoint ACL, cleanup and recovery remain unverified. The previously documented Windows snapshot failure and five live canary skips remain open.

## Recommendation

1. Review both local feature branches and the source ownership, distribution, licensing and disclosure boundaries before separately approving publication or integration.
2. Verify function-header ingestion with the actual AutoDoc tool. Keep the existing automation library until its remaining callers migrate; reconcile the dirty original toolkit worktree rather than overwriting it.
3. Keep the UI's simulated JSON non-executable and continue product input integration against the flat validated CLI contract without enabling device writes.
4. Complete authoritative consumer discovery and target compatibility, checkpoint/cleanup and HA safeguards before considering live mutation. Device access and traffic require their own explicit scope and approvals.
