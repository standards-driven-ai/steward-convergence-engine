---
backlog_item_uuid: 8ad45c28-110a-48c3-bda0-8c2dc8135956
backlog_item_slug: threads-in-opencode-before-compaction
title: "Threads have no compaction hook in OpenCode"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "When a steward session runs in OpenCode, or OpenCode is found to offer a hook that can refuse compaction"
concerns: [guardrails]
related_records:
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# Threads have no compaction hook in OpenCode

## What

A steward session in OpenCode is held to its threads by the stop guard, but nothing acts before its conversation is compacted: no hook refuses a manual compaction while a thread is only noted, keeps the open threads in the summary, or gives the session back its steward session UUIDs afterwards, as Claude Code's hooks do (`guideline:threads` § Before Compaction).

## Why It Matters

A thread noted in OpenCode is never lost (it is in the request log), but its context can be compacted away before it is recorded, and after compaction the session may not know its own `--session-uuid`.

## Context to Resume

- Where it came from: building `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`.
- OpenCode's plugin interface: the session hook `compaction` receives the session's request (its system prompt and messages among them) and may set a `result`, a summary of its own, to skip the model's request; it has no field that refuses a compaction (OpenCode source, `packages/plugin/src/promise/session.ts`, `SessionCompaction` and `SessionCompactionResult`, https://github.com/anomalyco/opencode/blob/dev/packages/plugin/src/promise/session.ts, branch `dev`, read 2026-12-15). The kernel reads it the same way (its `guideline:stop-guard` § Compaction).
- **Why it was not built with the threads (2026-12-15).** The maintainer asked for it to be built and tested live if that was easy. It was not easy, for three reasons. This machine has OpenCode v2.4.4 but no local model, and Ollama has no model downloaded. `opencode run` offers no way to start a compaction (`opencode run --help`, OpenCode v2.4.4). And the `compaction` hook would have to add the steward's instructions to the session's request without replacing OpenCode's own summary, which can only be confirmed by a live run.
- **Defined target:** an OpenCode plugin of the steward's that, on compaction, adds the summary instructions `steward-threads hook claude-code-pre-compact` prints today, through a harness-neutral `steward-threads` hook; or, better, a harness-neutral pre-compaction check in the kernel that asks the stop guard's conditions, which this engine would then use for both harnesses.
- **Known gap meanwhile:** in OpenCode, threads are held only by the stop guard.

## Intended Shape

A harness-neutral hook command, an OpenCode adapter, and the harness support matrix updated.
