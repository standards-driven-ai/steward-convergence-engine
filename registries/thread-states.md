---
registry_uuid: 50f07e89-3c20-4848-9078-cecf0a979f1b
registry_slug: thread-states
title: "Thread States"
record_schema_version: 1
standing: draft
---

# Thread States

The state of a steward thread, derived from the request log's thread events: each event kind moves it to one state. Backed by `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`; the rules: `guideline:threads`.

| Value | Meaning |
| --- | --- |
| `noted` | Noted in one line, with a pointer to where it came up; its context is still only in the conversation |
| `recorded` | A backlog item, a request or an ask now holds it, with the context another session needs to resume it |
| `merged` | The work that holds it reached its repository's default branch |
| `closed` | It goes no further, for the reason recorded |
