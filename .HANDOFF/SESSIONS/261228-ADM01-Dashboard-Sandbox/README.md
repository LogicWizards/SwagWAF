# SwagWAF dashboard local sandbox

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Candidate-aligned local planning UI with verified sandbox publication.
# CREATED: 261228 BY: Joe Negron - LogicWizards
# UPDATED: 261228 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS: VALIDATED LOCAL SANDBOX; LOCAL WRAP; NOT PUSHED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Canonical source and publishing command | [Dashboard README](../../../dashboard/README.md) |
| Exact validation outcome | [TESTING.md](TESTING.md) |
| Prior closed QA session | [Overnight wrap](../261228-ADM01-Overnight-Wrap/README.md) |
| Current state | [STATE.md](../../STATE.md) |

## Current facts

The owner selected dashboard/local-sandbox continuation with no device access. This is a new branch, `design/261228-swagwaf-dashboard-sandbox`, from local QA wrap `8d96489`. The historical design branch and unrelated websites working tree remain unchanged. No device or Credential Manager access was performed.

The existing SwagWAF mockup is now tracked as canonical source in `dashboard/`; the existing IIS-DEV page is its deployed copy, not a separate editable fork. The theme and logo remain reused from the existing dashboard. No production report, DNS mockup, navigation or IIS configuration was changed.

The editor now uses actual candidate group names and three actual setting keys, including the milliseconds request window. It builds validated, non-executable JSON sample plans and clearly labeled terminal simulation. Inherit mode proposes no records or removal, blanks are omitted, changes invalidate stale previews and invalid numeric edits block generation. No effective settings or deployed identity are claimed.

## Validation and wrap

Local publication verified both source/deployed hashes. Browser interaction checks passed for global/VIP settings, invalid values, empty selections, inheritance and stale preview. Download-event waiting initially timed out; the agent stopped and the owner authorized diagnosis. The original download was then found on disk: its 1,032 bytes and SHA-256 exactly matched the rendered JSON. No duplicate download or speculative application fix was needed.

Remaining browser checks passed: all 20 controls have hover explanations, the page fits a 390-pixel viewport, the existing logo/theme load and the checked reload/simulation has no script errors or HTTP requests. This is local file-page validation, not IIS routing/authentication or device acceptance. The session wraps locally on the sandbox branch; push and merge remain separately approved.

Next: owner visual review of the existing IIS-DEV SwagWAF page. Use the canonical source and publisher for changes; do not independently edit the deployed copy. Before real wiring, agree the backend contract and explicitly scoped device permissions, readback, exact diff and recovery gates. Other candidate setting fields and effective-policy readback remain unimplemented.

Future live-canary access details supplied by the owner are operational context only, not a standing device-operation scope and not stored in user memory. Live source reconciliation, test traffic, credentials and deployment remain outside this session.
