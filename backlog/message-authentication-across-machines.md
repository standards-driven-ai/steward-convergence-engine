---
backlog_item_uuid: 63eb1fc0-cacf-4ace-af29-927ba35530d1
backlog_item_slug: message-authentication-across-machines
title: "Message authentication, built with the first transport that crosses machines"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-06
discovered_by: "A steward engine session, 2026-12-06"
trigger: "When the first transport that carries messages between machines is built"
concerns: [privacy]
related_records:
  - {record_kind: decision, record_uuid: 05c2460e-4199-4a6b-a5e1-b1355438fe2c, record_title: "The steward and an engine exchange messages through a message queue; neither reads the other's transcript"}
  - {record_kind: decision, record_uuid: f692442e-1728-4c8f-b50e-a57e2128a4fa, record_title: "One steward session holds a request at a time, and a repeated effect is harmless"}
---

# Message authentication, built with the first transport that crosses machines

## What

Every message header has an authentication field (`decision:2026-12-03-messages-pass-through-a-message-queue`). On one machine and one account it stays empty: nothing signs a message and nothing verifies one. This item is the work of filling and checking it.

## Why It Matters

On one machine every party runs as the same account, so a signature guards only against confusion, which the holder's epoch already catches (`decision:2026-12-03-one-steward-session-holds-a-request`). Once messages cross machines, a message can come from somewhere the receiver does not control, and an unauthenticated message there could open, amend or cancel work. The maintainer ruled on 2026-12-06: "it's alright to skip message authentication until they move across machines. Though we should track that in the backlog."

## Context to Resume

- The seam and the other commitments for messaging across machines: `backlog/distributed-steward-engine-messaging.md`.
- The field is in the header from the first message, so adding authentication changes what fills it and what checks it, not the message format.
- Open questions: what holds each party's key; whether the transport authenticates the connection, each message, or both; how a key is revoked when a host is lost.

## Intended Shape

The sending tool signs each message; the receiving tool refuses a message whose authentication is missing or wrong and records the refusal where the sender can see it. A message on one machine may still leave the field empty.
