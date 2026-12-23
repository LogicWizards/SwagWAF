# Contributing to SwagWAF

```text
# NOTES: CONTRIBUTING.md
# ABSTRACT: Contribution, review, testing and privacy guidance.
# CREATED: 261214 BY: Joe Negron - LogicWizards
# UPDATED: 261215 BY: Joe Negron - LogicWizards
# VERSION: 0.4.x
# ARCHITECT: Joe Negron
# TECHLEAD: Joe Negron
# STAGE: DRAFT
```

Thank you for helping improve SwagWAF. For substantial work, open an issue
describing the proposal and obtain the project owner's approval before starting.
The owner reviews contributions and decides what to accept.

1. Discuss the proposed change and its intended scope in the issue. Do not
   include sensitive details; report vulnerabilities as described in
   [SECURITY.md](SECURITY.md).
2. Work in a branch of your fork. Keep the change focused and include relevant
   documentation and tests.
3. Run the applicable offline tests and describe results and limitations in the
   pull request. See the [test guide](tests/README.md). Never run device or
   network security tests without explicit authorization for the target,
   source and test window.
4. Review the entire submission, including examples, screenshots, logs and
   commit history, for credentials and identifying operational details.
   The [redaction examples](examples/redaction/README.md) can help, but do
   not replace a manual review.
5. Link the issue in the pull request and explain the change, validation and
   any remaining risks. Be responsive to review.

Participation is subject to the [code of conduct](CODE_OF_CONDUCT.md). Existing
development-branch licensing is [GPL version 3 only](LICENSE) (GPL-3.0-only).
Previously published versions retain the licenses granted with those versions.
