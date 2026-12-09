---
backlog_item_uuid: 338cb20b-81c7-4844-a717-1a34bf840a45
backlog_item_slug: associating-inbound-messages-with-requests
title: "Placing an inbound message: a new request, or more of an active one"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-03
discovered_by: "A steward engine session, 2026-12-03"
trigger: "Before the steward accepts a message from any channel that does not arrive already inside a request"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
  - {record_kind: decision, record_uuid: 3ed2e137-d796-4ffe-ac6b-65b7203e211a, record_title: "The steward routes automatically; nobody carries work between sessions"}
  - {record_kind: decision, record_uuid: 29e6f2db-33d9-4508-9e56-23e8c99d4ec2, record_title: "Asks are separated from a conversation and routed one by one"}
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
---

# Placing an inbound message: a new request, or more of an active one

## What

A message from the dedicated interface arrives already inside a request. A spoken or chat message does not. Something must decide whether it starts a new request or adds to an active one, and deliver it to that request's steward session, without the person choosing a session. The maintainer raised this on 2026-12-03 as the consequence of spoken and chat channels that bears on today's design. The maintainer ruled on 2026-12-03 that this is not deferred. The rule is now a draft Decision, `decision:2026-12-03-reception-places-every-inbound-message`; what remains is building and tuning it.

## Why It Matters

`decision:2026-11-23-the-steward-routes-automatically` ends carrying. A person who must pick which steward session to speak to is carrying. And both mistakes cost: adding a message to the wrong request amends work in flight, since a restated ask amends the earlier one; opening a new request for something that belonged to an active one starts a second engine session on the same matter, against "parts of a request are never split across instances of one engine" (`decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed`).

## Context to Resume

The step is named **reception**, distinct from an engine's own intake step. Its rules are in the Decision above and are not restated here.

### What the records carry for it

In `decision:2026-12-03-the-request-log-is-a-record-of-events` (the intent summary, participants, bindings and open questions per request), `decision:2026-12-03-messages-pass-through-a-message-queue` (the origin on a message that carries a person's words) and `decision:2026-12-03-one-steward-session-holds-a-request` (reception's own place).

### Open

- Whether a steward session may hold several requests at once (those opened in it) or must hand each to a holder of its own. The consideration recommends allowing several, since the session a member is speaking to already has the context.
- What a spoken acknowledgement should say when a message is held for confirmation and the person has walked away (`backlog/spoken-and-multi-channel-steward-interaction.md`).

### Experiments

Run on 2026-12-03 on a synthetic corpus (the steward-messaging experiments, X10): two classifiers agreed on all 40 clear cases; placing by binding alone gave the most wrong additions (four of 14 threaded messages had drifted); both classifiers with a question on disagreement left two wrong additions and asked 18 times in 60. Timing was measured per batch, not per message.

To run next, on the maintainer's real requests, framed as X10b in the consideration's report: the same comparison with real wording, a closed question that checks each binding, and time measured per message.

## Intended Shape

- Reception's tools: open a request, place a message, announce and undo a placement, answer an authorized request for information from the log.
- The closed questions for a binding and for association, with the classifier comparison log extended to them, and checks that answer in under a second as they become available.
- Association cases added to the routing test corpus.
