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
trigger: "When the steward organizes the merge of a Change's related pull requests"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
  - {record_kind: decision, record_uuid: 0b7cd3a2-ca59-4b76-b690-07fcf7348991, record_title: "The steward commits its operational records directly"}
  - {record_kind: decision, record_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d, record_title: "The request log goes on a side branch per request, merged with the request's other pull requests"}
---

# Request-log commits reach the group workspace's shared default branch

## What

Request-log commits stay on each request's side branch in this machine's checkout (`decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request`). Nothing pushes the branch or opens its pull request, so the records never reach the shared default branch that other hosts read.

## Why It Matters

`decision:2026-12-03-the-request-log-is-a-record-of-events` § Rationale relies on committing so that "a lost machine does not lose the log", and its title says the log is built to be shared across hosts. Local, unpushed commits deliver neither: a lost machine loses every event since the last manual push, and a second host sees none of this host's events.

## Context to Resume

- Each write commits only what the steward wrote (`guideline:reception-and-the-request-log` § The Request Log); who commits engines' own messages is open (`backlog:who-commits-engines-own-messages`).
- Hosts writing one request push the same branch, taking in each other's commits by merging, never a rebase; the files they add are new paths holding a UUID, so those merges, and the pull request's, have no conflict (`guideline:reception-and-the-request-log` § The Request Log), two hosts' acknowledgements of one message included (the kernel's `guideline:engine-messages` § Where Messages Are Kept).

## Intended Shape

**Target:** the steward pushes `request-log/<request_uuid>`, merging in the remote branch first, and opens, or updates, its pull request to the group workspace's default branch; when it organizes the merge of the request's pull requests, the request log's is merged with them, as `guideline:reception-and-the-request-log` § The Request Log requires and by whoever `other.pull_requests_merged_by` names. A failed push or merge is an error naming the commits not merged. Once the request log's pull request merges, the steward removes the request's worktree. **Trigger:** when the steward organizes the merge of a Change's related pull requests. **Gap meanwhile:** each request's log lives only on this machine's side branch, so a lost machine loses it and no other host sees it.
