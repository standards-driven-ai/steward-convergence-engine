---
decision_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d
decision_slug: 2026-12-09-request-log-commits-go-on-the-group-workspaces-default-branch
title: "The steward commits the request log on a side branch per host, merged into the group workspace's default branch by pull request"
record_schema_version: 1
scope: repository
decided_on: 2026-12-09
concerns: [change-control]
decision_form: directive
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-09, stated_at: "2026-12-09T12:38:14Z"}
extends:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
revises:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts", section: Rationale}
  - {record_kind: decision, record_uuid: 0b7cd3a2-ca59-4b76-b690-07fcf7348991, record_title: "The steward commits its operational records directly", section: Decision}
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests", section: Decision}
---

# The steward commits the request log on a side branch per host, merged into the group workspace's default branch by pull request

## Challenge Statement

`decision:2026-12-03-the-request-log-is-a-record-of-events` has the steward commit each request-log record as it is written, but names no branch; its Rationale, like `decision:2026-11-24-the-steward-commits-operational-records`, says operational records need no pull request, and `decision:2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine` has the maintainer merge every pull request. Committing in the member's checkout would disturb it, and two hosts writing one branch, or one file, would conflict.

## Decision

- The steward commits each request-log record it writes, and nothing else with it, on this host's side branch `request-log/<host_uuid>`, in its own worktree of the group workspace. The member's checkout and its branch play no part.
- Every file it writes is a new path holding a UUID, written once and never edited, so hosts' side branches merge without conflict.
- A side branch reaches the default branch only as a pull request. The steward opens or updates it, and merges it with a merge commit when it organizes the merge of the request's related pull requests, never before, with no person's review: an exception to the maintainer merging every pull request. Nothing is fast-forwarded, rebased or force-pushed, and no history is rewritten.
- Until that is built, nothing is pushed (`backlog:request-log-commits-reach-the-shared-default-branch`).

The rules: `guideline:reception-and-the-request-log` § The Request Log.

## Rationale

Members always work on side branches, so the steward does too: its own worktree keeps it out of the member's checkout, and a branch per host keeps hosts from writing the same branch. Merging the log with the request's related pull requests puts the record on the default branch together with the work it records, and merge commits keep every host's history. New paths holding a UUID are what keep those merges free of conflicts.

**When to revisit:** when the steward organizes the merge of a request's pull requests (`backlog:request-log-commits-reach-the-shared-default-branch`).

## Options Considered

No alternative was weighed: this Decision records a directive.

## Consequences

- Until pushing is built, records exist only on this machine's side branch: a lost machine loses them, and no other host sees them, so the extended Decision's aim that a lost machine does not lose the log is not met.
- The group workspace git-ignores `.claude/worktrees/`, where the steward keeps its worktree.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
