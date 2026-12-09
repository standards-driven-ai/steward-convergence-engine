---
backlog_item_uuid: 0d3e8c79-08d7-498a-9ce3-201f431b89c5
backlog_item_slug: sending-an-ask-requires-its-routing-decision
title: "Whether steward-messages send requires a routing decision for the ask"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session acting on review findings, 2026-12-09"
trigger: "When an ask is first sent to an engine without a routing decision recorded for it, or on request"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
---

# Whether steward-messages send requires a routing decision for the ask

## What

`steward-messages send ENGINE ask --ask …` checks that the engine is in this machine's engine catalog, but not that a routing decision for that ask routed it to that engine. It is an open question whether `send` should also require that decision. Nobody has decided it.

## Why It Matters

If `send` requires the decision, an ask can never reach an engine without a record of why it went there, so every route shows up in the misroute evidence. If it doesn't, a session can send an ask that was never routed or was routed elsewhere, and the request log would not show it.

## Context to Resume

- The question was first raised in the retired backlog item `messages-send-checks-the-engine-catalog`, whose catalog check is now built (`messages/cli.py`, `require_catalogued`). The review of the fixes on 2026-12-09 found the question had been dropped. The maintainer ruled that it should be carried here, not decided.
- Requiring a decision would join two tools that are separate so far: `steward-messages` reads the request log's queue, and `steward-route` writes its events.
- Kinds other than `ask` (`answer`, `cancel`, `status-request` and others) concern an ask that was already sent, so the question is only about `ask`.

## Intended Shape

**Target:** a ruling by the maintainer. If the ruling is yes, `send … ask` refuses an ask with no `routing-decision` to that engine, unless a later `routing-correction` routes it there, and a test covers each case. **Trigger:** when an ask is first sent to an engine without a routing decision recorded for it, or on request. **Gap meanwhile:** the pattern's steps record the decision before sending, but nothing enforces it.
