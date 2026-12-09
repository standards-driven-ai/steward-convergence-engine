---
backlog_item_uuid: 09c7c03a-46b8-44bf-94f9-aa2788482cdd
backlog_item_slug: who-commits-engines-own-messages
title: "Who commits the messages engines write to a request's queue"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session acting on review findings, 2026-12-09"
trigger: "Before request-log commits are pushed, or on request"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
---

# Who commits the messages engines write to a request's queue

## What

An engine's session writes its messages into the request's queue with the kernel's `engine-signal` (the kernel's `guideline:engine-messages` § Using engine-signal, which names no commit), and the steward commits only what it wrote (`guideline:reception-and-the-request-log` § The Request Log). Who commits engines' messages is undecided.

## Why It Matters

Until someone commits them, engines' messages exist only in this machine's working tree, so a lost machine loses them.

## Context to Resume

- Commit 6f5c97f changed the steward from committing the request's whole queue, engines' messages included, to committing only its own records, and left this question open.
- Who could commit them: the steward, the engine's session, or another tool.
- Constraints: the steward commits only what it wrote; only the request's holder writes for the steward (`guideline:messages-between-steward-and-engines` § The Steward's Tool); `engine-signal` is the engines' writer.

## Intended Shape

**Target:** a ruling on who commits engines' messages, then that committer and a test. **Trigger:** before request-log commits are pushed (`backlog:request-log-commits-reach-the-shared-default-branch`), or on request. **Gap meanwhile:** engines' messages stay uncommitted in the steward's worktree.
