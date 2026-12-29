# Redaction examples

```text
# NOTES: README.md
# ABSTRACT: Synthetic contributor redaction examples and limitations.
# CREATED: 261214 BY: Joe Negron - LogicWizards
# UPDATED: 261214 BY: Joe Negron - LogicWizards
# VERSION: 0.4.x
# ARCHITECT: Joe Negron
# TECHLEAD: Joe Negron
# STAGE: DRAFT
```
<!--TODO: always add a blurb about the tool(s) that required to use stuff like this, what it does and why, and links to the public repo if someone needs to install it -->
These equivalent [YAML](redactor-rules.example.yaml) and
[JSON](redactor-rules.example.json) configurations are synthetic starting
points for [redactor](https://github.com/wwwizards/redactor), not complete
privacy filters. YAML supports comments and requires PyYAML in the Python
environment running redactor; JSON does not require PyYAML.
If redactor warns that YAML could not be loaded, stop: it may continue using
only built-in rules.

The examples replace selected fictional names and override redactor's
`ipv4_public` pattern to mask whole IPv4 addresses, including common private
addresses. Redactor's built-in email rule also remains active. Literal name
matches are case-sensitive; customize them in a private rules file outside
the repository. Never publish real customer identifiers or alias mappings.
Redactor's statistics can include matching patterns, so treat output from
private rules as sensitive too.

From the SwagWAF root, preview the synthetic input with either configuration:

```text
python <path-to-redactor.py> --input examples/redaction/synthetic-input.txt --config examples/redaction/redactor-rules.example.json --no-base-config --plain-text --dry-run --stats
```

Replace the JSON path with `examples/redaction/redactor-rules.example.yaml`
to preview YAML. `--no-base-config` skips redactor's auto-discovered base and
custom files, not its built-in defaults. Dry-run reports counts; it does not
display or write the redacted content. To inspect output, omit `--dry-run` and
set `--output` to a restricted directory outside the repository. Compare the
result with [synthetic-expected.txt](synthetic-expected.txt).

Before sharing actual material, keep a restricted original, review the output
and complete submission manually, including commit history. These examples do
not cover IPv6, credentials, arbitrary hostnames, usernames, paths, screenshots,
or all sensitive information. The IPv4 pattern does not match first-octet-zero
addresses and can mistake some four-part versions for addresses. Redaction can
also remove meaningful data. Do not run these examples on executable source,
fixtures, or deployable configuration without an explicit, reviewed purpose.
