# Draft Design Specification: Age-Encrypted Gist Message Bridge

```
# --------------------------------------------------------------------------
# NOTES:    DESIGN-SPEC-DRAFT.md
# ABSTRACT: Review-only proposal for a possible asynchronous encrypted message bridge.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# STATUS:   DRAFT - NOT APPROVED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Session motion and approval boundary | [Session README](README.md) |
| Threat and trust analysis | [Analysis](ANALYSIS.md) |
| Current project queue | [Trestle Board](../../../TRESTLE-BOARD.md) |

## 1. Purpose

Evaluate, without implementation, whether age encryption combined with GitHub Gists could serve as a small asynchronous transport for non-sensitive, human-reviewed coordination messages between explicitly approved participants.

This is not a production design, approval to use GitHub for SwagWAF operational data, or permission to create a prototype. If the intended use requires confidentiality of metadata, authenticated delivery, guaranteed deletion, high availability, or automated command execution, this proposal is not sufficient.

## 2. Proposed operating model

1. A sender prepares a small, schema-constrained message.
2. The message is encrypted to an approved recipient using age.
3. A separately specified and independently verifiable sender-authentication mechanism signs the canonical message envelope. age encryption by itself does not authenticate the sender.
4. An authorized publisher uploads only the encrypted artifact to a Gist using a narrowly scoped, owner-approved GitHub identity.
5. The recipient retrieves and decrypts the artifact, verifies the sender signature, validates message schema and expiry, and rejects duplicate or out-of-sequence messages.
6. A human reviews the message and decides whether to act. The bridge never executes a message as a command or changes infrastructure.

Steps above describe a candidate design, not implemented behavior. The signature scheme, key custody and distribution, sequence model, GitHub authorization method, message schema, retention policy, and approval procedure remain open.

## 3. Data classification and exclusions

The bridge should be limited to low-sensitivity coordination text approved by the owner. Never transmit credentials, tokens, private keys, personal information, fleet identifiers, network addresses, device configuration, incident details, security findings, logs, commands, or data whose confidentiality or integrity is operationally important.

If a legitimate workflow needs any excluded data, stop and select a purpose-built, approved transport with appropriate access control, audit, retention, and revocation.

## 4. Security properties and explicit non-properties

| Property | Proposal |
|---|---|
| Payload confidentiality | age encryption to the intended recipient, subject to correct recipient-key verification |
| Sender authenticity | Requires an additional signature mechanism; not provided by age encryption alone |
| Integrity | Encryption detects ciphertext modification; signature verification must bind sender and canonical message |
| Replay resistance | Requires message identifiers, expiry, and recipient-maintained duplicate/sequence state |
| Access control | GitHub account/API authorization controls who can publish or retrieve; a secret Gist URL is not access control |
| Metadata confidentiality | Not provided; Gist metadata, URL, timing, history, forks, account identity, file sizes, and activity may be observable |
| Revocation | Deleting or editing a Gist cannot reliably erase copies, forks, cached data, or history; key rotation does not retract already copied plaintext |
| Delivery assurance | Best effort only; no guarantee of availability, ordering, uniqueness, or timely notification |
| Automation safety | Messages are inert data; no automated execution or configuration changes |

## 5. Message envelope candidate

The final wire format is intentionally undecided. A future design may define a canonical envelope with fields such as protocol version, message identifier, sender key identifier, recipient key identifier, creation time, expiry, sequence value, content type, and encrypted payload. Signature coverage must be specified over a canonical representation, and every field affecting routing, validity, or meaning must be authenticated.

No sample payloads, real identifiers, key material, credentials, or live Gist URLs are part of this draft.

## 6. Key and identity lifecycle questions

Before any prototype is considered, the owner must approve how participant identities are verified out of band, how signing and recipient keys are generated and stored, how a compromised or departed participant is removed, how keys are rotated, how key identifiers are pinned, and how recovery is handled. Public keys must not be trusted merely because they were delivered through the same Gist channel.

Key generation and exchange are explicitly outside this session.

## 7. Operational controls to evaluate

- Require explicit owner approval for each participant and use case.
- Require human review before accepting or acting on a message.
- Reject invalid signatures, unknown keys, expired messages, malformed envelopes, duplicates, and unsupported versions.
- Bound payload size and polling frequency; handle API errors and rate limits without silently dropping messages.
- Keep credentials out of source, logs, message bodies, and session documentation.
- Use a minimally privileged, owner-controlled publishing identity if a prototype is separately authorized.
- Define retention and incident handling while acknowledging that deletion cannot guarantee erasure.
- Keep this transport disconnected from device access, deployment tools, credentials, and automated command paths.

## 8. Alternatives and comparison

The next review should compare this proposal with an approved private collaboration channel and a purpose-built encrypted messaging or secret-sharing service. Compare sender authentication, metadata exposure, access revocation, auditability, key lifecycle, retention, operational burden, and suitability for the actual message classification. Do not select Gist solely because it is convenient.

## 9. Acceptance questions for owner review

1. Is any Gist-based transport acceptable for the proposed low-sensitivity message class?
2. Which participants and use cases, if any, are in scope?
3. Is the owner willing to approve a separate prototype plan after design review?
4. What signature and key lifecycle requirements must be met before that plan is considered?
5. Which approved alternatives should be compared before choosing a transport?

## 10. Decision status

**Pending owner review.** This draft does not authorize code, API access, key generation, Gist creation or modification, account setup, real messages, or operational use.
