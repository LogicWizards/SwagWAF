# 261218-ADM01-Age-Encrypted-Gist-Bridge-Design

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/README.md
# ABSTRACT: Owner-review motion and bounded design handoff for a possible age-encrypted Gist bridge.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards - board link and metaheader fields
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA
# VERSION:  0.1.1
# ARCHITECT: JN
# TECHLEAD: JN
# SESSION-ROLE: ADM01
# STATUS:   PROPOSED - OWNER REVIEW REQUIRED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Active project queue | [TRESTLEBOARD.md](../../../TRESTLEBOARD.md) |
| Workflow | [Project protocol](../../PROTOCOL.md) |
| Draft under review | [Design specification](DESIGN-SPEC-DRAFT.md) |
| Research and risks | [Analysis](ANALYSIS.md) |
| Scope and evidence status | [Testing](TESTING.md) |

## Summary

This session records a proposal to investigate an age-encrypted, GitHub Gist-based asynchronous message bridge. It is a design document for review, not a decision to build or use the bridge. The initial draft framed the mechanism as a low-sensitivity, human-reviewed coordination channel; the owner's later clarification says the actual goal is lightweight inter-host messaging.

The initial proposal explored whether the mechanism could carry low-sensitivity, human-reviewed coordination messages. That framing is now known to be too narrow and should not be treated as an accepted requirement. A Gist URL, account identity, file names, update history, forks, timing, and approximate content size may be visible. GitHub's “secret” Gists are unlisted rather than private. age encryption does not prove sender identity, prevent replay, or provide revocation.

## Motion

**Motion submitted:** Evaluate an age-encrypted Gist-based inter-host message relay. The initial draft is incomplete for that goal; clarify payload classification and required delivery guarantees before deciding whether Gist is suitable or authorizing prototype planning.

**Decision:** Pending owner review. No implementation or operational use is authorized by this motion.

## Scope and stop conditions

In scope: public-source research, threat and trust analysis, and a reviewable design proposal.

Out of scope unless separately approved: generating or importing keys, creating throwaway or production accounts, testing GitHub APIs, creating or editing Gists, exchanging real messages, storing credentials, building a prototype, automating consumption, or connecting the bridge to SwagWAF operations.

Stop and return to the owner if the proposal requires transmitting credentials, personal information, fleet details, incident evidence, configuration, commands, or other sensitive material. Do not treat a proposal to investigate as approval to perform any out-of-scope action.

## Review request

The current draft is not ready for prototype approval. First clarify whether best-effort store-and-forward is acceptable or whether durable delivery, ordering, acknowledgements, and retries are required. Then revise the design, compare suitable alternatives, and make any prototype decision separately.

## Owner clarification 261218

The intended goal is inter-host communication as a lightweight, “poor man's Redis/RabbitMQ” service, not merely human-reviewed coordination. The current draft is narrower than that goal and should not be approved as-is. The required delivery semantics (best-effort versus durable, ordered, acknowledged, and retried delivery) and permitted payload classification need clarification before revising the design.

For encryption from host A to host B, A needs B's verified public recipient key; B keeps the corresponding private decryption key. For a reply, B needs A's public recipient key, and A keeps A's private decryption key. Sender authentication is a separate role: A signs with A's private signing key, and B verifies with A's public signing key. These private keys are not interchangeable or shared. A key directory or hub may help with discovery or relaying but is not required for the encryption operation itself.

The owner further clarified that communication may be one-to-one or one-to-many. Initial messages may be short status notices and references, visible to authorized group members after decryption in a scrollable toolkit-dashboard feed with a detail modal. It is not yet decided whether each recipient client decrypts locally or an authenticated dashboard service decrypts centrally. The example message includes a requested AutoExec.BOT follow-up; message receipt must not launch automation. Until separately approved, the safe assumption is display/details only, with any future action requiring an explicit human confirmation and allow-listed input.
