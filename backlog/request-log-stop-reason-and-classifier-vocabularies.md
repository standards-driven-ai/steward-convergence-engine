---
backlog_item_uuid: b1a74665-c2d0-4c09-b6f1-c2b81afbcb60
backlog_item_slug: request-log-stop-reason-and-classifier-vocabularies
title: "Vocabularies for the request log's stop reason and second classifier"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-22
discovered_by: "A sweep of free-text fields in every engine's record kinds, 2026-12-22"
trigger: "The next change to the request-log event shape or to steward-route's record or stop commands, or before routing is measured against the second classifier, whichever comes first"
concerns: [vocabulary]
related_records:
  - {record_kind: pattern, record_uuid: 017be2af-d8a1-43bf-ae85-30491cdc037a, record_title: "A Request-Log Event"}
  - {record_kind: decision, record_uuid: db7b876a-1c84-4a06-a5e8-f419bf18d853, record_title: "Routing is checked against a corpus of expected routings and a second classifier, kept on evidence"}
---

# Vocabularies for the request log's stop reason and second classifier

## What

Two fields of `pattern:request-log-event` hold free text where the values form a closed set:

- `run-stopped`'s `reason`: why the steward stopped an engine session. `steward-route stop --reason` takes any non-empty text (`src/steward_convergence_engine/routing/engine_sessions.py`, `stop_engine_session`).
- `second_classification.classifier`: what produced the second classification. `steward-route record --second-classifier` takes any text, and the pattern's example writes `closed-question service` (`src/steward_convergence_engine/routing/operations.py`).

This item is to add two registries to this engine, one for the reasons a run stops and one for the classifiers, and to make `steward-route` refuse a value outside them.

## Why It Matters

- `decision:2026-11-23-routing-is-checked-against-a-corpus-and-a-second-classifier` keeps the second classifier only on evidence, and `guideline:routing` § Checking Routing allows several classifiers. Comparing classifiers means grouping events by `classifier`, and free text splits one classifier across spellings (`closed-question service`, `closed question service`, a model name), so the evidence is miscounted.
- Stop reasons say why runs end: finished, stalled, misrouted, stopped by the member. They are useful only when they can be counted. Free text turns that into reading every event.
- The log is shared across hosts and written by tools. A closed set lets every host's `steward-route` write the same value, and lets a reader check an event without knowing who wrote it.

## Context to Resume

- Found by a sweep of free-text fields across every engine's record kinds on 2026-12-22, confirmed against `origin/main` at 8b31f6f9d5bf53e145d606b732bc779b27eae1ea: the pattern (§ Fields by Kind, § A Classified Ask) and the code take both as free text.
- The request-log event is a data shape (`pattern:request-log-event`), not a record kind, so its fields are not typed through `record-kinds.yaml`. The registries are this engine's own (`task record -- new registry`), and `steward-route` validates against them when it writes, as it already does for `event_kind` against `registry:request-log-event-kinds`.
- `run-stopped` may still need room for a few words. One option is a `reason` from the vocabulary plus an optional free-text `note`. Another is the vocabulary value alone. Decide which when the vocabulary is drafted.
- Keep two other `reason` fields apart. A classified ask's `reason` (why this kind and this engine) and `routing-correction`'s `reason` are explanations, and stay text.
- A classifier value names a kind of classifier (the intake session's model, a closed-question service), not a vendor or a model version: the guideline's own wording. A model and its version, if needed, belong in a separate field.
- Events already written are never edited (`pattern:request-log-event` § Applies To). Readers must therefore accept the earlier free-text values, or a mapping must translate them when they are read.
- Not part of this item, also found by the sweep: `engine` and `classified_result_kind` could be references to the catalogued engine and result kind, and `occurred_at` could be checked as a time.

## Intended Shape

- Two registries, created with `task record -- new registry`, with their Decision, listed in `registries/registry.md`.
- `pattern:request-log-event` names them in § Fields by Kind and § A Classified Ask, and `pattern:steward-route-commands` says `--reason` on `stop` and `--second-classifier` on `record` take a value from them.
- `steward-route` refuses any other value (exit 2), with tests for the refusal and for reading earlier free-text events.
