---
decision_uuid: a7beb95a-8c83-4019-a707-f76a29ed004e
decision_slug: 2026-12-03-a-message-is-delivered-at-least-once-and-acted-on-once
title: "A message is delivered at least once and acted on once"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A message is delivered at least once and acted on once

## Challenge Statement

A signal that never arrives leaves finished work unintegrated with nobody the wiser, and a message acted on twice can open the same ask twice. Sessions crash, machines restart, and a message may be handed to a session more than once. The guarantee has to hold on one machine today and over a network later.

## Decision

A message is delivered at least once, until acknowledged, and acted on once, by identifiers derived from the message. Order holds within one stream only; unreadable mail is rejected visibly; unacknowledged messages are shown in the log.

The rules: `guideline:messages-between-steward-and-engines` § Delivery.

## Rationale

Of the two ways this channel can fail, silent loss is the worse: a lost `ready` or `need` leaves work stranded with nobody aware, while a duplicate can be recognized and ignored. So delivery errs toward repeating, and the receiver is made responsible for recognizing a repeat.

Exactly-once delivery cannot be had across a crash; at-least-once delivery with a receiver that recognizes a repeat gives the same effect and survives one. In a local trial on 2026-12-03 a relay killed between delivering and saving its place repeated 42 of 200 messages and lost none; with the receiver keeping the identifiers it had acted on, all 200 took effect once, in order.

**When to revisit:** if a kind of message is found whose effect cannot be made repeatable.

## Options Considered

### At least once, with receivers that recognize a repeat (chosen)

**Advantages**

- Survives a crash at any point, losing nothing.
- A network transport can give the same guarantee, so the design does not change when messages cross machines.
- Acting once is enforced by the tools, not left to a session's memory.

**Disadvantages**

- Every receiver must keep what it has acted on.
- Every effect a message causes must be given an identifier derived from the message.

### At most once

Deliver, and never again.

**Advantages**

- No duplicates to handle; receivers keep nothing.

**Disadvantages**

- A crash at the wrong moment loses a message silently, the worst failure this channel has.
- Nothing shows that a message was lost, so stranded work goes unnoticed.

## Consequences

- The tools, not the sessions, keep the acknowledgements and refuse repeats.
- Kinds whose effect creates something (`need` creating an ask) must derive what they create from the message.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
