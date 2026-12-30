# SwagWAF dashboard sandbox source

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Canonical static source for the existing IIS-DEV SwagWAF console.
# CREATED: 261228 BY: Joe Negron - LogicWizards
# UPDATED: 261228 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Candidate settings implementation | [iRule source](../src/iRule-SwagWAF.tcl) |
| Sandbox session and boundaries | [Session handoff](../.HANDOFF/SESSIONS/261228-ADM01-Dashboard-Sandbox/README.md) |
| Validation | [TESTING.md](../.HANDOFF/SESSIONS/261228-ADM01-Dashboard-Sandbox/TESTING.md) |
| Narrow local publisher | [Publish-Sandbox.ps1](Publish-Sandbox.ps1) |

This directory is the canonical source; the two files under `C:\inetpub\BigIPReport\ReportsDEV\swagwaf-console-mockup` are its deployed sandbox copy. Do not edit that copy as an independent fork. The console reuses the existing sibling dashboard CSS, favicon and logo rather than vendoring another theme. Opening this source directory directly will not resolve those deployment-relative assets.

Run `pwsh -File .\dashboard\Publish-Sandbox.ps1` from the repository root in the assigned terminal. It overwrites only the two existing SwagWAF sandbox files and verifies their SHA-256 hashes. It does not touch DNS, production reports, IIS configuration, dashboard navigation, credentials or a device. Publication is local and is not atomic; a copy error must be reported and reconciled rather than claimed as success.

Open `file:///C:/inetpub/BigIPReport/ReportsDEV/swagwaf-console-mockup/index.html` for a local visual preview. IIS HTTP routing and authentication remain separate validation.

The page validates positive integer edits, renders a local JSON sample plan and downloads it through a browser Blob. It uses the candidate's `max_requests`, `window_ms`, `block_seconds`, `/Common/dg_swagwaf_defaults` and `<partition-qualified-VIP>_DG` naming. Other candidate settings are not exposed yet. Empty fields are omitted; inherit mode proposes no VIP records and does not remove existing overrides. Cross-VIP policy stays `WARN_ONLY`. These are pending edits, not fetched or effective settings.

The JSON is explicitly non-executable and simulation-only. The candidate reference is local, not authoritative device readback. No API, SSH, TLS identity, Credential Manager, persistence or device transport is implemented. A real backend, scoped authorization, original-record/attachment preservation, exact diff, recovery snapshots and live gates remain required before any future apply action.
