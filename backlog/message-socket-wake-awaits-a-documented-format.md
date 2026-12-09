---
backlog_item_uuid: bf0bc216-af10-4cb9-bd5f-61f91d6c9903
backlog_item_slug: message-socket-wake-awaits-a-documented-format
title: "The message-socket wake on Claude Code, built once its message format is documented"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-06
discovered_by: "A steward engine session, 2026-12-06"
trigger: "When the harness's owner documents the message format of Claude Code's message socket"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 3472be2e-e819-4d76-ad71-e3b27bccd453, record_title: "A wake carries identifiers only, and each harness delivers it its own way"}
---

# The message-socket wake on Claude Code, built once its message format is documented

## What

Claude Code accepts messages posted to a session's message socket from outside, and such a post woke an idle session in a trial on 2026-12-03. The format of the post is not documented by the harness's owner; it had to be read out of the installed program, and one setting drops such posts silently. Until the format is documented, the wake on Claude Code is the wait the session arms itself, and the socket post is not built (`decision:2026-12-03-a-wake-carries-identifiers-only`).

## Why It Matters

The socket post would wake a session that has not armed its wait, for example one resumed without its flags, which the self-armed wait cannot do. Building on an undocumented format means a harness update can break the wake without notice. The maintainer ruled on 2026-12-06 to wait for the documentation, "but let's proceed and ensure this gets done", so this item keeps the work from being lost.

## Context to Resume

- What the trial found: a post woke an idle session and folded into a running turn; the format was read from the installed program; one setting that blocks messages between sessions dropped posts silently. Auto mode was not tried.
- Check the harness's documentation for the message socket at each Claude Code release the steward adopts.

## Intended Shape

A second Claude Code wake adapter behind the same interface as the self-armed wait, posting only the constant wake sentence. A test shows it delivers in auto mode and fails loudly, not silently, under the setting that drops posts.
