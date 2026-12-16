---
registry_uuid: bac43450-a6e1-43ba-a9b0-10dd9c3fc58a
registry_slug: request-log-event-kinds
title: "Request Log Event Kinds"
record_schema_version: 1
standing: active
---

# Request Log Event Kinds

The `event_kind` of each event in a request's stream of the request log (`events/{request}/`), which `steward-route` and `steward-threads` write and read; a holder change is its own event under `holders/` (`guideline:messages-between-steward-and-engines` § Holding a Request). Backed by `decision:2026-12-03-the-request-log-is-a-record-of-events`, `decision:2026-12-09-the-steward-routes-automatically-and-reports-each-route` and, for the thread kinds, `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded` (a draft); the fields of each: `pattern:request-log-event`.

| Value | Meaning |
| --- | --- |
| `request-opened` | A request was opened: its first event |
| `routing-decision` | An ask was classified to a result kind and routed to an engine that produces it |
| `routing-correction` | A member corrected a routing decision: the misroute record |
| `unproduced-kind` | An ask was classified to a result kind no catalogued engine produces, so it was brought to the member rather than routed |
| `run-started` | An engine session was started for the request: the harness, its command and the session host it runs in |
| `run-stopped` | The steward stopped an engine session it started for the request, and why |
| `thread-noted` | An ask or side idea that came up in a steward session was noted as a thread, in one line with a pointer to its context (`guideline:threads`) |
| `thread-recorded` | A noted thread is now held by a backlog item, a request or an ask, with the context to resume it |
| `thread-merged` | The work holding a recorded thread was merged |
| `thread-closed` | A thread goes no further, and why |
