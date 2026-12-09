---
backlog_item_uuid: 06e147d4-2028-486b-8588-c7e7e0f3096c
backlog_item_slug: kernel-message-queue-paths-for-a-shared-request-log
title: "The kernel's message queue returns the paths it writes, and no two hosts write the same acknowledgement"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [debt]
discovered_on: 2026-12-09
discovered_by: "A steward engine session acting on review findings, 2026-12-09"
trigger: "When the kernel change lands and the pin moves"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d, record_title: "The steward commits the request log on a side branch per host, merged into the group workspace's default branch by pull request"}
---

# The kernel's message queue returns the paths it writes, and no two hosts write the same acknowledgement

## What

The kernel owns the message queue's layout (`guideline:messages-between-steward-and-engines` § The Message Queue). Two parts of it do not fit a request log that hosts merge (`decision:2026-12-09-request-log-commits-go-on-the-group-workspaces-default-branch`):

- `DirectoryQueue.append_message` and `add_acknowledgement` do not return the path they write (`convergence_engine_kernel.messages.transport`, `DirectoryQueue`, at the pinned kernel commit `5c04237`), so the steward rebuilds it to commit it (`messages.steward_mail`, `message_path` and `acknowledgement_path`).
- A message is named `{sequence}-{message_uuid}.md` and an acknowledgement `{message_uuid}.yaml` (`convergence_engine_kernel.messages.transport`, `DirectoryQueue`, at the pinned kernel commit `5c04237`). A message's name holds its own UUID, but two hosts can repeat a stream's sequence; two hosts acknowledging one message would write the same name.

## Why It Matters

A kernel layout change would leave the steward committing paths that do not exist. Two hosts could repeat a stream's sequence, leaving its order unclear, and two hosts' acknowledgements of one message would conflict when merged.

## Context to Resume

- Origin: the side-branch ruling (`decision:2026-12-09-request-log-commits-go-on-the-group-workspaces-default-branch`) and Question 9 of https://github.com/standards-driven-ai/steward-convergence-engine/pull/1.
- Owner: the kernel (`convergence_engine_kernel.messages.transport`). The change is made there and reaches the steward when the pin moves; the steward renaming around it was declined (Question 9).
- Constraints: every file the steward writes is a new path holding a UUID (`guideline:reception-and-the-request-log` § The Request Log); until the change lands, the steward's helpers must match the kernel's current names.
- Open: how a stream is ordered when two hosts' messages share a sequence.

## Intended Shape

**Target:** the queue's write methods return the path they wrote, and every name they write is unique to its writer; the steward drops its own path helpers. **Trigger:** when the kernel change lands and the pin moves. **Gap meanwhile:** the steward's helpers copy the kernel's naming, and one stream must be written from one host at a time.
