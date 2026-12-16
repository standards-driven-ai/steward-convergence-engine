---
backlog_item_uuid: dcefdf99-253a-48c1-a8e9-65ad34d33f2f
backlog_item_slug: grouping-asks-by-the-work-not-the-request
title: "Grouping asks by the work they touch, not by the request they came in"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea, improvement]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "Once the idea is worked through: run a consideration with experiments before building"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: df74ec28-5019-4e34-a20e-e3e8b9995611, record_title: "One pull request per request per repository, merged by the steward as engines report ready"}
  - {record_kind: backlog_item, record_uuid: 338cb20b-81c7-4844-a717-1a34bf840a45, record_title: "Placing an inbound message: a new request, or more of an active one"}
---

# Grouping asks by the work they touch, not by the request they came in

## What

The steward groups work by what it touches, not by the request it came in through. When a new ask arrives, the steward compares its **footprint** (the use cases, services, client screens, platform sections, records and paths it would touch) with the coverage of each in-flight Change: its `covers_records` and the paths of its commits. An ask related to an in-flight Change is **bundled** into that Change and its bundle automatically, unless someone asks that it be held so the other work can go out first.

## Why It Matters

Two Changes that touch the same records or paths, worked apart, conflict at merge and are reviewed twice; bundled, they are reviewed and merged once. This reframes the earlier goal of routing a new message to an existing request (`backlog:associating-inbound-messages-with-requests`): the point was never the request, but batching for efficiency and avoiding merge conflicts.

## Context to Resume

- Where it came from: the maintainer's steward request of 2026-12-15 (request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).
- **Defined target:** a footprint for each ask, computed from its restated intent and the records and paths it names; each in-flight Change's coverage, from `covers_records` (a field the maintainer's rulings in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245` add to the Change template, its Decision drafted in the kernel's Change-support pull request, convergence-engine-kernel #17 (branch `kernel/change-support`), an open draft when read on 2026-12-16) and the paths of its trailered commits; a comparison that says related or not, with its evidence; and a bundling step that adds the ask to the related Change's bundle and reports it to the member, who may hold it.
- **Known gap meanwhile:** the steward routes each ask on its own, so related asks can become separate Changes that conflict at merge; reception only places a message in a request, by conversation (`guideline:reception-and-the-request-log` § Reception).
- **Open question:** whether a new Change should bundle with in-flight Changes or stack after they merge. Bundling avoids a conflict and a second review but lets one slow Change hold the others; stacking keeps each Change small and lets the first go out, but every stacked Change waits and may need rebasing. A rule may depend on the overlap's size and the in-flight Change's state.
- **Constraints:** one commit belongs to exactly one Change, a Change may have many commits, and a pull request may hold many Changes (the maintainer's rulings in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, the last also the kernel's `decision:2026-11-24-a-change-records-one-change-to-one-thing`; the Decisions for the first two drafted in the kernel's Change-support pull request, convergence-engine-kernel #17 (branch `kernel/change-support`), an open draft when read on 2026-12-16). A Change moves whole; it is never split (`guideline:merging-and-changes` § One Pull Request per Request per Repository).
- **Trigger:** once the idea is worked through, run `procedure:consideration` with experiments (for example on the request log's real asks: how often footprints overlap, and what bundling against stacking would have cost) before anything is built.

## Intended Shape

A footprint step in routing, a coverage reader over in-flight Changes, a bundling rule with a hold, a Decision ruling bundle-or-stack on the consideration's evidence, and routing corpus cases for related and unrelated asks.
