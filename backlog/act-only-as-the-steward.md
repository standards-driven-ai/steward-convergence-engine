---
backlog_item_uuid: f812d42d-e57f-44d5-b18a-78160c5f41a0
backlog_item_slug: act-only-as-the-steward
title: "The steward session acts only as the steward"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "The maintainer's review of the 2026-12-09 launch session"
trigger: "The next session that routes the group's requests across repositories"
concerns: [session-conduct, change-control]
related_records:
  - {record_kind: pattern, record_uuid: f7313788-d37d-43b5-9c11-54f2e80932c0, record_title: "Acting as the Steward"}
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests"}
---

# The steward session acts only as the steward

## What

A session acting as the steward acts only as the steward: it routes each ask to the session of the repository that owns its result, logs each ask in the request log, and organizes the merges, and it never does the owning repository's work itself. On 2026-12-09, by the maintainer's review of that day's launch, the main session did not act solely as the steward. It edited, merged and ratified across the kernel, the standards repository and the engines directly, and coordinated agents itself, instead of routing each ask to the owning repository's session and organizing the merges as the steward. Concretely:

- **Direct merges.** It merged pull requests itself rather than organizing their merge (`guideline:merging-and-changes` § Who Merges).
- **Direct ratification.** It wrote ratification marks in other repositories rather than leaving each to the owning repository's session and the member's approval there.
- **Agents briefed outside the request log.** It briefed agents directly, so their asks, routes and results are in no request's log (`guideline:reception-and-the-request-log` § The Request Log).
- **No asks logged for the kernel or standards work.** The work it did in the kernel and the standards repository was never recorded as asks, so it was neither routed nor tracked to completion.

## Why It Matters

The request log is how the group sees what was asked, where it went and what came of it. Work done outside it cannot be routed, corrected, measured or audited, and a steward that edits and merges in other repositories bypasses their owning sessions' plans, checks and reviews.

## Context to Resume

- How a routing session works: `pattern:acting-as-the-steward`; the rules it applies: `guideline:routing`, `guideline:reception-and-the-request-log`, `guideline:merging-and-changes`.
- Who merges until open source: `decision:2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine`.
- Open: how a session tells when it has stopped acting as the steward, and what it does when an owning repository has no session running.

## Intended Shape

`pattern:acting-as-the-steward` states what the steward never does itself (edit, ratify or merge in another repository, or brief an agent outside the request log), and every ask, the kernel's and the standards repository's included, is opened, routed and tracked with `task route` and `task messages`. A check, where one is decidable, flags a steward session's commits outside its own repository and request log.
