# Analysis: Age-Encrypted Gist Bridge Proposal

```
# --------------------------------------------------------------------------
# NOTES:    ANALYSIS.md
# ABSTRACT: Evidence-backed trust boundaries, risks, and alternatives for the draft proposal.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards - board link and metaheader fields
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA
# VERSION:  0.1.1
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS:   DRAFT - OWNER REVIEW REQUIRED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Proposal | [Draft design specification](DESIGN-SPEC-DRAFT.md) |
| Scope and motion | [Session README](README.md) |
| Active queue | [Trestle Board](../../../TRESTLEBOARD.md) |

## Findings

### Gist visibility

GitHub describes secret Gists as unlisted, not private. Anyone who obtains the URL may view them; Gists may be copied, forked, or appear in other people's history. A Gist therefore does not supply recipient authorization or reliable deletion. Even with an encrypted payload, its existence, account, activity, timing, size, file names, URL, and revision history can expose metadata.

Sources: [GitHub: Creating gists](https://docs.github.com/en/get-started/writing-on-github/editing-and-sharing-content-with-gists/creating-gists) and [GitHub REST API: Gists](https://docs.github.com/en/rest/gists/gists).

### Encryption and sender identity

age provides a simple file-encryption format, but its design does not establish who created a ciphertext. Encryption to a recipient key therefore does not establish sender identity, and replay protection is not supplied by encryption alone. A message design would need a separate signature/authentication layer, canonical signed fields, expiry, and receiver-side replay tracking. The signing key must be verified independently of the Gist channel.

Sources: [age project README](https://raw.githubusercontent.com/FiloSottile/age/main/README.md) and [C2SP age specification](https://raw.githubusercontent.com/C2SP/C2SP/main/age.md).

### Authorization and lifecycle

Publishing or changing Gists uses a GitHub identity with the corresponding account/API permissions. That credential becomes a sensitive capability and must not be embedded in code, handoffs, or message payloads. Gist edits, deletion, or key rotation cannot guarantee removal of previously copied ciphertext or plaintext. A compromised GitHub account or publishing credential could publish misleading, stale, or malicious content; cryptographic sender verification and human review remain necessary.

### Suitability

The initial draft's low-sensitivity, human-reviewed use case would only be best-effort. The owner clarified a broader inter-host messaging goal, so that initial conclusion does not establish suitability for a broker-like service. A private collaboration or purpose-built secure messaging service may better address access control and lifecycle requirements; compare options before selecting a channel.

The owner clarified that the intended goal is lightweight inter-host messaging similar to a minimal Redis/RabbitMQ service. The analysis above does not establish that Gists can satisfy that goal. Gist polling and edits do not by themselves define durable delivery, ordering, acknowledgements, retries, deduplication, or multi-writer coordination. Those are open requirements; compare the required semantics with an actual broker before treating Gist as a candidate.

The clarified user interface is a one-to-one or one-to-many feed on the toolkit dashboard. If each recipient client decrypts locally, each client needs its own private recipient key and must be able to retrieve the ciphertext. If a dashboard service decrypts centrally, that service becomes a high-trust key custodian and plaintext access point. The current decision is to compare these trust models, not to choose one. A feed item may request a follow-up, but message receipt must not execute it; display-only is the safe baseline until a separately authorized human-confirmed action flow is defined.

## Proposed safeguards, subject to approval

- Restrict the classification to low-sensitivity coordination text and maintain an explicit exclusion list.
- Authenticate senders independently, sign a canonical envelope, and verify keys out of band.
- Enforce expiry, unique identifiers, sequence or replay state, schema validation, and size limits.
- Require human review; messages must be inert data, never executable commands.
- Treat URLs, filenames, account identity, activity, size, timestamps, revisions, and forks as exposed metadata.
- Use least-privilege publishing credentials only after separate authorization; never place credentials in the repository or session artifacts.
- Provide clear errors and fail closed on missing keys, invalid signatures, malformed messages, expired content, or API failures.
- Define retention, recovery, key rotation, compromise response, and participant removal before a prototype.

## Research limitations

This analysis uses public documentation only. No account, Gist, API, key, credential, private message, or operational environment was accessed. Product behavior and available API authorization scopes must be rechecked before any separately approved prototype because public documentation and service behavior can change.
