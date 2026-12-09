---
backlog_item_uuid: 06e147d4-2028-486b-8588-c7e7e0f3096c
backlog_item_slug: kernel-message-queue-paths-for-a-shared-request-log
title: "The kernel's message queue returns the paths it writes, and no two hosts write the same name"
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

# The kernel's message queue returns the paths it writes, and no two hosts write the same name

## What

The kernel owns the message queue's layout (`guideline:messages-between-steward-and-engines` § The Message Queue). Two parts of it do not fit a request log that hosts merge (`decision:2026-12-09-request-log-commits-go-on-the-group-workspaces-default-branch`):

- `DirectoryQueue.append_message` and `add_acknowledgement` do not return the path they write, so the steward rebuilds it to commit it (`messages.steward_mail`, `message_path` and `acknowledgement_path`).
- A message is named by its stream's sequence, which two hosts can repeat, and an acknowledgement by the acknowledged message's UUID, which two hosts acknowledging one message would both write.

## Why It Matters

A kernel layout change would leave the steward committing paths that do not exist. Two hosts' records for one stream could repeat a sequence or conflict when merged.

## Context to Resume

- Owner: the kernel (`convergence_engine_kernel.messages.transport`). The change is made there and reaches the steward when the pin moves.

## Intended Shape

**Target:** the queue's write methods return the path they wrote, and every name they write is unique to its writer; the steward drops its own path helpers. **Trigger:** when the kernel change lands and the pin moves. **Gap meanwhile:** the steward's helpers copy the kernel's naming, and one stream must be written from one host at a time.
