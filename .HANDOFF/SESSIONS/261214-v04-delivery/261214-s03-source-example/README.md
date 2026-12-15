# Session: v0.4.x source-exception example

```text
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Approved exception record format and synthetic parser fixture.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Situation

The owner approved an optional per-VIP IP exception data group, distinct from
sparse per-VIP settings overrides. The source-exception group is named
`<full VIP path>_sources_DG`.

## Background

Source records contain an IP or CIDR and semicolon-separated `mode`, `owner`,
`reason`, and UTC `expires` metadata. The initial approved mode is
`rate-observe`; no other mode was approved by this decision.

## Assessment

A [synthetic example](../../../../examples/data-groups/example-vip_sources_DG.conf)
and parser test were added. The test initially failed because the example did
not exist, then passed with the example. This establishes fixture compatibility
with the existing parser, not a runtime behavior fix.

The full offline PyST run used Python 3.14.3 and PyST 0.1.4: 17 tests
discovered, 12 passed, zero failed or errored, five device tests skipped,
exit status 0. The exact local command and test IDs are retained in the session
workspace. The iRule does not yet consume the exception group.

The existing example updater disables TLS verification and replaces a data
group without preview or backup; it does not meet the approved deployment
contract. No appliance was queried and no independent review was completed.

## Recommendation

Resolve exception precedence, invalid-record behavior, and policy freshness
before implementing runtime consumption. Continue to treat all device evidence
and deployment approval as separate gates.
