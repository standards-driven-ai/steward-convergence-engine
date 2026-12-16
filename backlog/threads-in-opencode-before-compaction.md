---
backlog_item_uuid: 8ad45c28-110a-48c3-bda0-8c2dc8135956
backlog_item_slug: threads-in-opencode-before-compaction
title: "OpenCode's compaction summaries are not shown to keep the steward's threads"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "When a steward session runs in OpenCode with a model that can be tested, or OpenCode is found to offer a hook that can refuse compaction or add context after one"
concerns: [guardrails]
related_records:
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# OpenCode's compaction summaries are not shown to keep the steward's threads

## What

A steward session in OpenCode is held to its threads by the stop guard, and the steward's plugin, `.opencode/plugins/steward-threads.js`, adds the summary instructions (`steward-threads hook opencode-compaction`) to each compaction request (`guideline:threads` § Before Compaction). Nothing yet shows that the summary keeps them, nothing refuses a manual compaction, and nothing gives the session back its steward session UUIDs and open threads afterwards, as Claude Code's hooks do.

## Why It Matters

A thread noted in OpenCode is never lost (it is in the request log), but an ask not yet noted can be compacted away, and after compaction the session may not know its own `--session-uuid`.

## Context to Resume

- Where it came from: building `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`. The maintainer asked for the plugin to be built and tested live (ST-Q7, steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).
- **OpenCode's interface (v2.4.4).** The session hook `compaction` receives the summary request's `system` parts, `messages` and tools, and may set a `result`, a summary of its own, to skip the model's request; it has no field that refuses a compaction (OpenCode source, `packages/plugin/src/promise/session.ts`, `SessionCompaction` and `SessionCompactionResult`, tag `v2.4.4`, https://github.com/anomalyco/opencode/blob/v2.4.4/packages/plugin/src/promise/session.ts). OpenCode appends its own summary prompt after the hook has run, as the last user message, and that prompt tells the model to "Leave out instructions and setup the assistant was given rather than told by the user", naming "the session ID" among them (OpenCode source, `packages/core/src/session/compaction.ts`, `buildPrompt` and the request it sends, tag `v2.4.4`, https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/session/compaction.ts). A manual compaction is started by `POST /api/session/:sessionID/compact` on `opencode serve` (OpenCode source, `packages/protocol/src/groups/session.ts`, `session.compact`, tag `v2.4.4`, https://github.com/anomalyco/opencode/blob/v2.4.4/packages/protocol/src/groups/session.ts); `opencode run` has no way to (`opencode run --help`, v2.4.4).
- **The live test (2026-12-16).** OpenCode v2.4.4 with a local model, `qwen3:4b-instruct` (4 billion parameters) through Ollama, in a session bound to a steward session with one noted thread, compacted by the endpoint above. A scratch plugin recorded each compaction request as sent.
  - With the instructions as a system part (the plugin as committed): the request carried them verbatim, at the end of the system message, and OpenCode's summary prompt was the last message, unchanged. The compaction completed in OpenCode's template. The summary kept none of it: no steward session UUID, no thread.
  - With the instructions as a user message instead, just before OpenCode's prompt: the summary kept the thread's and the request's identifiers, but not the steward session UUID, and it took the open thread for the session's objective, dropping what the session had actually done. That misleads the next agent, so the plugin keeps the system part.
  - So the hook adds the steward's instructions without replacing OpenCode's summary, but with this model the summary does not keep them. A larger model has not been tried.
- **Defined target:** a way for an OpenCode session to keep its steward state across compaction that does not rest on the summarizer: most likely the plugin also adding the session's steward session UUIDs and open threads to each model request through OpenCode's `context` session hook, as the SessionStart hook does after a Claude Code compaction; then a live test of a summary with a stronger model. Better still, a harness-neutral pre-compaction check in the kernel that asks the stop guard's conditions, which this engine would use for both harnesses.
- **Known gap meanwhile:** in OpenCode, threads are held by the stop guard; asks not yet noted may be lost to a compaction.

## Intended Shape

The `context` hook in the steward's OpenCode plugin, its `steward-threads` hook command, a live test, and the harness support matrix updated.
