---
registry_uuid: bac43450-a6e1-43ba-a9b0-10dd9c3fc58a
registry_slug: request-log-event-kinds
title: "Request Log Event Kinds"
record_schema_version: 1
standing: active
---

# Request Log Event Kinds

The `event_kind` of each event in a request's stream of the request log (`events/{request}/`), which `steward-route` writes and reads; a holder change is its own event under `holders/` (`guideline:messages-between-steward-and-engines` § Holding a Request). Backed by `decision:2026-12-03-the-request-log-is-a-record-of-events` and `decision:2026-12-09-the-steward-routes-automatically-and-reports-each-route`; the fields of each: `pattern:request-log-event`.

| Value | Meaning |
| --- | --- |
| `request-opened` | A request was opened: its first event |
| `routing-decision` | An ask was classified to a result kind and routed to an engine that produces it |
| `routing-correction` | A member corrected a routing decision: the misroute record |
| `unproduced-kind` | An ask was classified to a result kind no catalogued engine produces, so it was brought to the member rather than routed |
| `run-started` | An engine session was started for the request: the harness, its command and the session host it runs in |
| `run-stopped` | The steward stopped an engine session it started for the request, and why |
