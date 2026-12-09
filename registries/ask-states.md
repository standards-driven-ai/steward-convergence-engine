---
registry_uuid: 07cf1722-4fb1-43ea-b9f1-0b98bbe5b67a
registry_slug: ask-states
title: "Ask States"
record_schema_version: 1
standing: active
---

# Ask States

The state of an ask in the steward's request log, derived from the log's events. A request has no state of its own: it is active while any ask is in flight and quiet otherwise. Backed by `decision:2026-12-03-the-request-log-is-a-record-of-events`; the log's rules: `guideline:reception-and-the-request-log` § The Request Log.

| Value | Meaning |
| --- | --- |
| `open` | Separated from the conversation and recorded, not yet being worked |
| `in-flight` | Routed, with an engine run working it |
| `complete` | Finished, with its evidence recorded |
| `abandoned` | Given up without a result |
| `closed-early` | Ended before completion by a member's choice, such as a cancel |
