---
registry_uuid: f7ffb540-1834-44dc-b699-d79359c63066
registry_slug: thread-destinations
title: "Thread Destinations"
record_schema_version: 1
standing: draft
---

# Thread Destinations

What a recorded thread is held by, named in its `thread-recorded` event's `recorded_as`. Backed by `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`; the rules: `guideline:threads` § Recording a Thread.

| Value | Meaning |
| --- | --- |
| `backlog-item` | A backlog item in a repository, named by its slug and the repository's slug |
| `request` | A request in the request log, named by its UUID |
| `ask` | An ask routed in the request log, named by its identifier |
