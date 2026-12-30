# Dashboard sandbox validation

```
# --------------------------------------------------------------------------
# NOTES: TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Browser checks, exact downloaded JSON and verified local publication.
# CREATED: 261228 BY: Joe Negron - LogicWizards
# UPDATED: 261228 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Final sandbox result: PASS, 261228

Local interaction, publication and actual JSON download checks pass. This is not IIS HTTP/authentication or appliance acceptance. The initial download-event timeout was reconciled under owner direction without repeating the download or changing application code.

| Check | Result |
|---|---|
| Starting branch identity/status | Clean at `8d96489`, then new `design/261228-swagwaf-dashboard-sandbox` |
| Narrow local publisher | PASS: two deployed files match source SHA-256 |
| Global JSON plan and two selected devices | PASS: correct defaults group, `window_ms=2000`, simulation-only/non-executable |
| Invalid numeric edits | PASS: zero, negative, fractional and over-UI-limit values block both simulation and JSON |
| Empty target/artifact selection | PASS: explicit blocked state |
| VIP editor and records | PASS: correct partition-qualified `_DG`, selected values and blank omission |
| Stale preview | PASS: operator-note edit invalidates previous JSON |
| HTML-like operator note | PASS: remains text, no image element inserted in terminal output |
| Inherit mode | PASS: inputs disabled, no proposed records or deletion |
| Actual browser download | PASS: saved JSON exactly matches rendered preview, 1,032 bytes |
| Hover coverage | PASS: all 20 input/select/button controls carry explanations |
| Mobile width | PASS: 390-pixel viewport, document scroll width 375 |
| Logo/theme | PASS: loaded logo and expected gray theme |
| Reload/simulation script and HTTP checks | PASS: zero script errors and zero HTTP requests during checked run |
| Documentation and commit procedure | Existing header/redactor/link validators and scoped whitespace checks required before the local commit |

The export click saved `swagwaf-sample-plan.json` in Downloads. Saved-file and browser-preview SHA-256 both equal `711f2a82245723c30aaee070f5cce7fcef4ce4e84146a24ccec81b6b8ea29a9d`. Its parsed shape is simulation-only and non-executable, with the expected VIP group, inherit mode and no deletion. The Playwright download event was not delivered to the test, despite successful filesystem delivery. The underlying event-routing cause was not established; no application fault is inferred. The single test-generated download is cleaned up after validation.

## Publication identity

- `index.html`: `CC6EB64B84B5740663852B247B4CE8DD0F912061AAA28177DEACFB5D869904B9`
- `app.js`: `C70E34EB629B633DE8E2FDBD7C08B204FC4272F864781FDB1EDB1FCB3538F9E1`

The existing dashboard assets loaded in the local file preview. IIS HTTP routing/authentication was not tested. No runtime candidate suite was rerun; no device traffic, credential retrieval or directory query was performed.

## Reproduction

Run [Publish-Sandbox.ps1](../../../dashboard/Publish-Sandbox.ps1) through the assigned `ADM01.QA` terminal, then open the existing IIS-DEV SwagWAF page via its local file URL. Enter sample positive values, choose a target/artifact and submit a simulation. Check invalid positive-integer inputs, empty selections, VIP naming, omitted blank fields, inherit mode and stale-preview invalidation. For export, click Download sample plan once and verify the actual saved file against the on-page JSON bytes; a missing automation event does not establish failure. Confirm hover descriptions, 390-pixel layout and no unexpected script/network activity.
