---
pattern_uuid: 017be2af-d8a1-43bf-ae85-30491cdc037a
pattern_slug: request-log-event
title: "A Request-Log Event"
record_schema_version: 2
scope: repository
standing: active
pattern_type: data-shape
related_paths: [src/steward_convergence_engine/routing/request_log.py, src/steward_convergence_engine/threads/operations.py, src/steward_convergence_engine/routing/operations.py, src/steward_convergence_engine/routing/engine_sessions.py]
governed_by:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
---

# A Request-Log Event

## Applies To

One event in a request's stream of the request log: a YAML file at `events/{request}/{event_uuid}.yaml` in the request log on the request's side branch, written once by `steward-route` or `steward-threads` and never edited, then read back by them and by anything that derives a request's state. The rules for the log: `guideline:reception-and-the-request-log` § The Request Log. A holder change is its own file under `holders/`, and messages and their acknowledgements are the message queue's (`guideline:messages-between-steward-and-engines`); neither takes this shape.

## Shape

### Every Event

Every event carries these fields, in this order around the fields of its kind.

| Field | Holds |
| --- | --- |
| `event_uuid` | A version 7 UUID, minted by the tool; also the file's name, so the directory lists in the order events happened |
| `event_kind` | A value from `registry:request-log-event-kinds` |
| `request` | The request's identifier: a version 7 UUID, minted by `open` |
| (the fields of its kind) | § Fields by Kind |
| `session_uuid` | The steward session that wrote it: the version 4 UUID `steward-route open` minted and printed for that session |
| `host_uuid` | The machine that wrote it: the host UUID in this machine's kernel settings (the kernel's `guideline:configuration` § This Machine's Settings) |
| `occurred_at` | When it was written, in UTC (`2026-12-09T08:00:00Z`) |

An event never holds a path, a process or terminal identifier, or a harness's own session identifier: those are true only of one machine (`guideline:reception-and-the-request-log` § The Request Log).

### Fields by Kind

| `event_kind` | Fields |
| --- | --- |
| `request-opened` | `intent_summary` (one line); `participant_member_uuids` (each a version 4 `member_uuid`); `conversation` (where it is happening) |
| `routing-decision` | § A Classified Ask, then `engine` (the slug chosen) and `engines_producing_kind` (every catalogued engine producing the kind when it was routed) |
| `unproduced-kind` | § A Classified Ask, and nothing more: no engine produced the kind, so the ask went to the member |
| `routing-correction` | `ask`; `corrects_event_uuid` (the `routing-decision` corrected); `was` and `corrected_to`, each `{result_kind, engine}`; `reason`; `corrected_by_member_uuid` |
| `run-started` | `engine`; `harness` (`claude-code` or `opencode`, the kernel's launch harnesses: `guideline:harness-support`); `harness_command` (the command and flags, as a list); `session_host` (`tmux`) |
| `run-stopped` | `engine`; `reason`; `session_host` |
| `thread-noted` | `thread` (a version 7 UUID, minted by `steward-threads note`); `line` (the thread, in one line); `context` (where it came up, so its context can be found) |
| `thread-recorded` | `thread`; `recorded_as`: `{destination, identifier}`, with `repository` (a slug) only for a `backlog-item` (`registry:thread-destinations`) |
| `thread-merged` | `thread`; `merged_in` (the pull request or commit that merged it) |
| `thread-closed` | `thread`; `reason` |

### A Classified Ask

| Field | Holds |
| --- | --- |
| `ask` | The ask's identifier: given when the ask was routed before, otherwise minted |
| `asked_in_members_words` | The ask as the member put it |
| `restated_intent` | The ask restated as intent |
| `classified_result_kind` | The result kind it was classified to |
| `reason` | Why this kind, and for a `routing-decision` why this engine |
| `confirmation` | Only when the member confirmed the restatement: `{confirmed_by_member_uuid, in_members_words}` |
| `second_classification` | Only when a second classifier ran: `{result_kind, classifier, agrees}`, `agrees` true when its kind is `classified_result_kind` |

## Example

```yaml
# events/01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31/01938a6e-61d0-7a3c-8f15-4b9e2d7c6a02.yaml
event_uuid: 01938a6e-61d0-7a3c-8f15-4b9e2d7c6a02
event_kind: routing-decision
request: 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31
ask: 01938a6e-61cf-7e28-b0d3-8a5f3e1c9b47
asked_in_members_words: I want people to book a table online
restated_intent: Diners can reserve a table without calling
classified_result_kind: use-case
reason: A new capability for diners, not yet specified, so a use case comes first
second_classification:
  result_kind: use-case
  classifier: closed-question service
  agrees: true
engine: software-product
engines_producing_kind:
- software-product
session_uuid: 6b1e0f4c-2d8a-4f53-9c71-e3a85d20b4f6
host_uuid: 9d27c6b0-4e1a-4c83-a5f2-7b0e3d91c468
occurred_at: '2026-12-09T08:00:00Z'
```

## Conformance Question

> Does the event carry `event_uuid`, `event_kind`, `request`, `session_uuid`, `host_uuid` and `occurred_at`, every field § Fields by Kind gives its kind other than those marked "only when", and no path or harness session identifier?
