# Anonymous canary handback: evidence boundary

```text
# --------------------------------------------------------------------------
# NOTES:    261221-ADM01-Anonymous-Canary-Handback/TESTING.md
# ABSTRACT: Observed baseline and limits; no active enforcement acceptance claimed.
# CREATED:  261221 BY: Joe Negron - LogicWizards
# STATUS:   DOCUMENTATION AND BENIGN BASELINE ONLY
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Delivery instructions | [README.md](README.md) |
| Previous offline results | [Windows regression](../261219-ADM01-Regression-Recheck/TESTING.md) |

## Final documentation checks

The public-document redactor dry-run reported zero replacements in STATE.md and both new handback documents. Relative file-link checks passed for all three complete documents; `git diff --check` passed. Manual publication review kept operational hostnames, addresses and raw logs out of the handback. These are documentation checks, not runtime acceptance.

## Observed on 261221

| Check | Result | Limit |
|---|---|---|
| Login with rule detached | Owner reports no change | Does not establish authentication root cause |
| Anonymous direct and VIP root | Each HTTP 200, 5,023 bytes | Curl used certificate-verification bypass; trust not validated |
| Effective IIS root anonymous authentication | Enabled | Protected applications remain separate |
| Subsequent anonymous VIP root | HTTP 200 with HSTS, no-store Cache-Control and nosniff | Generic headers do not identify candidate source |
| Collector snapshot after owner test | SwagWAF attachment listed again | Not final-candidate source readback |

No rate burst, payload rejection, expiry, data-group mutation, cross-VIP, HA or rollback test was performed for this handback. No new build marker has been implemented or deployed. No LDAP or Active Directory query was performed. No runtime source was changed and no offline suite was rerun for this documentation-only handback.
