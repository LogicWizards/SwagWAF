# Testing and Evidence

```
# --------------------------------------------------------------------------
# NOTES:    TESTING.md
# ABSTRACT: Scope and evidence source for the MAC-09 critical-path handoff.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# STATUS:   DOCUMENTATION ONLY
# --------------------------------------------------------------------------
```

## Scope

This handoff is documentation-only. No iRule, test, device, configuration, or production changes were made for this session. The branch carries the existing QA evidence as a prioritized handoff; the results below were not rerun here.

## Existing evidence referenced

- QA standby verify-only compile of `85b1c35de6da2e074a5be7291435e215052292c2`: pass with positive/negative controls; no rule attachment or config sync.
- Full offline regression: 65 discovered, 59 passed, one Windows snapshot-permission failure, five post-deploy skips; exit 1.
- All 41 Tcl stub tests in that report passed. This does not resolve the Windows failure or prove runtime behavior.
- Owner-reported public-facing app health is not independently verified in this handoff and is not tied to an identified source hash.

No deployment, runtime acceptance, SIEM verification, or release approval is claimed.
