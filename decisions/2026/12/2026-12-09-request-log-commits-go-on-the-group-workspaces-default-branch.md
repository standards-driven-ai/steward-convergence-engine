---
decision_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d
decision_slug: 2026-12-09-request-log-commits-go-on-the-group-workspaces-default-branch
title: "The steward commits the request log on the group workspace's default branch, on this machine until pushing is built"
record_schema_version: 1
scope: repository
decided_on: 2026-12-09
concerns: [change-control]
decision_form: directive
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-09, stated_at: "2026-12-09T12:30:48Z"}
extends:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
---

# The steward commits the request log on the group workspace's default branch, on this machine until pushing is built

## Challenge Statement

`decision:2026-12-03-the-request-log-is-a-record-of-events` has the steward commit each request-log record as it is written, but names no branch and says nothing of pushing. A checkout on another branch would put the records where no host reads them.

## Decision

- The steward commits request-log records on the group workspace's default branch, in this machine's checkout.
- `steward-route` and `steward-messages` refuse a checkout that is on any other branch.
- Records reach the shared default branch by merging: where hosts' records diverge they are merged, never rebased, and the default branch's history is never rewritten or force-pushed.
- Nothing is pushed until pushing is built (`backlog:request-log-commits-reach-the-shared-default-branch`); when it is built, it merges and never force-pushes.

The rules: `guideline:reception-and-the-request-log` § The Request Log.

## Rationale

The default branch is the one every host reads, so records committed anywhere else would not be found. Pushing needs its own failure handling, which is deferred until a second host or a lost machine needs it. Until then the extended Decision's aim that a lost machine does not lose the log is not met.

**When to revisit:** when pushing is built (`backlog:request-log-commits-reach-the-shared-default-branch`).

## Options Considered

No alternative was weighed: this Decision records a directive.

## Consequences

- A group workspace checkout on another branch must be switched back before the steward writes.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
