---
backlog_item_uuid: 3dfcfb65-797c-4a6b-87df-2f0ee3a0b599
backlog_item_slug: request-log-commits-reach-the-shared-default-branch
title: "Request-log commits reach the group workspace's shared default branch"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session acting on review findings, 2026-12-09"
trigger: "Before a second host writes to the group's request log, or before a lost machine has to be recovered from"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
  - {record_kind: decision, record_uuid: 0b7cd3a2-ca59-4b76-b690-07fcf7348991, record_title: "The steward commits its operational records directly"}
  - {record_kind: decision, record_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d, record_title: "The steward commits the request log on the group workspace's default branch, on this machine until pushing is built"}
---

# Request-log commits reach the group workspace's shared default branch

## What

Request-log commits stay in this machine's checkout (`decision:2026-12-09-request-log-commits-go-on-the-group-workspaces-default-branch`). They never reach the shared default branch that other hosts read.

## Why It Matters

`decision:2026-12-03-the-request-log-is-a-record-of-events` § Rationale relies on committing so that "a lost machine does not lose the log", and its title says the log is built to be shared across hosts. Local, unpushed commits deliver neither: a lost machine loses every event since the last manual push, and a second host sees none of this host's events.

## Context to Resume

- Each write commits only what the steward wrote (`guideline:reception-and-the-request-log` § The Request Log); who commits engines' own messages is open (`backlog:who-commits-engines-own-messages`).
- Two hosts pushing to one branch can race. The holder epoch already serializes the writers of one request (`guideline:messages-between-steward-and-engines` § Holding a Request), and events are files that are only ever added, so a merge before a push does not conflict.

## Intended Shape

**Target:** every committed record reaches the group workspace's shared default branch: the steward pushes after it commits, merging the remote's default branch first, never rebasing or force-pushing, and reports a failed push as an error naming the commits that were not pushed. **Trigger:** before a second host writes to the group's request log, or before a lost machine has to be recovered from. **Gap meanwhile:** the request log lives only in this machine's checkout until someone pushes the group workspace's default branch by hand.
