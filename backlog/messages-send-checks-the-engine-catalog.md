---
backlog_item_uuid: 13e4bb20-74d8-45ca-af17-d4bf7ef678b5
backlog_item_slug: messages-send-checks-the-engine-catalog
title: "steward-messages send checks the engine against the catalog"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session building steward-route, 2026-12-09"
trigger: "The next change to steward-messages, or the first message sent to an engine name that is not catalogued"
concerns: [guardrails]
related_records:
  - {record_kind: decision, record_uuid: 1177b893-7db3-4111-9c33-3286dfe6448a, record_title: "Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless"}
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
---

# steward-messages send checks the engine against the catalog

## What

`steward-messages send ENGINE KIND` accepts any engine name. Nothing checks that name against this machine's engine catalog, as `steward-route record` checks the engine it records.

## Why It Matters

A message sent to a misspelled or uncatalogued engine lands in a stream that no engine session reads, so the ask stalls silently. That breaks the rule that work is never lost without a signal.

## Context to Resume

- `steward_convergence_engine.messages.steward_mail.send_to_engine` takes `engine` as a free string.
- `steward_convergence_engine.routing.catalog.routable_engines` already lists the catalogued engines.
- Open question: whether `send` should also require a routing decision for the ask, rather than only a catalogued engine.

## Intended Shape

**Target:** `send` refuses an engine that is not catalogued, naming the engines that are, with a test for each case. **Gap until then:** the steward session sends only to the engine that `steward-route record` accepted.
