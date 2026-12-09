---
decision_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d
decision_slug: 2026-12-09-the-request-log-goes-on-a-side-branch-per-request
title: "The request log goes on a side branch per request, merged with the request's other pull requests"
record_schema_version: 1
scope: repository
decided_on: 2026-12-09
concerns: [change-control]
decision_form: directive
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-09, stated_at: "2026-12-09T13:22:19Z"}
extends:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
revises:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts", section: Rationale}
  - {record_kind: decision, record_uuid: 0b7cd3a2-ca59-4b76-b690-07fcf7348991, record_title: "The steward commits its operational records directly", section: Decision}
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests", section: Decision}
  - {record_kind: decision, record_uuid: e5e3daad-7dd6-4c9f-b7f7-8bd3a66fe0a0, record_title: "Squash merges are off by default, set when the steward is initialized", section: Decision}
related_records:
  - {record_kind: decision, record_uuid: df74ec28-5019-4e34-a20e-e3e8b9995611, record_title: "One pull request per request per repository, merged by the steward as engines report ready"}
---

# The request log goes on a side branch per request, merged with the request's other pull requests

## Challenge Statement

`decision:2026-12-03-the-request-log-is-a-record-of-events` has the steward commit each request-log record as it is written, but names no branch; its Rationale, like `decision:2026-11-24-the-steward-commits-operational-records`, says operational records need no pull request, and `decision:2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine` has the maintainer merge every pull request. Committing in the member's checkout would disturb it, and two hosts writing one file would conflict.

## Decision

- The steward commits each request-log record it writes, and nothing else with it, on the request's side branch `request-log/<request_uuid>`, in its own worktree for that request in the group workspace. The member's checkout and its branch play no part. Hosts writing the same request share its branch.
- Every file it writes is a new path holding a UUID, written once and never edited, so hosts' commits to one branch merge without conflict.
- The side branch is the request's own pull request in the group workspace (`decision:2026-11-27-one-pull-request-per-request-per-repository`), merged with the request's other pull requests. Those merge as `guideline:merging-and-changes` § Squash Merging sets; the request log's pull request always merges by a merge commit, squash merging on or off. The request log's own commits, and a host taking in the default branch or another host's commits, are merged, never fast-forwarded, rebased or force-pushed, and no history is rewritten.
- Until open source, who merges a request's pull requests is a group option, the group's alone (`registry:steward-configuration-options`), departing from the kernel's `decision:2026-12-08-the-groups-configuration-is-one-file-read-in-a-fixed-order`, where a member's own setting replaces the group's, until the kernel's `backlog:group-and-personal-settings` is built: the maintainer by default, or the steward when it organizes their merge.
- Until pushing is built, nothing is pushed (`backlog:request-log-commits-reach-the-shared-default-branch`).

The rules: `guideline:reception-and-the-request-log` § The Request Log; who merges: `guideline:merging-and-changes` § Who Merges.

## Rationale

Members always work on side branches, so the steward does too, in its own worktree, out of the member's checkout. A branch per request makes the log that request's own pull request, so its record reaches the default branch together with the work it records, and merge commits keep every host's history. New paths holding a UUID keep hosts' commits to one branch, and its merge, free of conflicts. Who merges is the group's choice: a maintainer reviewing during a session says when to merge, and a group may leave it to the steward.

**When to revisit:** when the steward organizes the merge of a request's pull requests (`backlog:request-log-commits-reach-the-shared-default-branch`).

## Options Considered

No alternative was weighed: this Decision records a directive.

## Consequences

- Until pushing is built, a request's records exist only on this machine's side branch: a lost machine loses them, and no other host sees them, so the extended Decision's aim that a lost machine does not lose the log is not met.
- The group workspace git-ignores `.claude/worktrees/`, where the steward keeps its worktrees.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
