---
backlog_item_uuid: e68d6b76-43a4-4bf2-b6ba-a310686d805e
backlog_item_slug: configurable-auto-merge
title: "Auto-merge to a default branch as a configurable option"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-12-15
discovered_by: "The maintainer's answers in steward request 01a27cc1-6a21-72aa-b14b-cdf3a0253245, 2026-12-15"
trigger: "When engines merge their own pull requests after open source, or a group asks to merge without the maintainer directing each"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests"}
  - {record_kind: decision, record_uuid: 88317a4a-07be-4db3-aef2-84cc84bbab28, record_title: "An agent that merges a pull request deletes its branch in the same command"}
---

# Auto-merge to a default branch as a configurable option

## What

Auto-merge to a repository's default branch as an option a group configures. The maintainer's words: "Merging into an integration branch is allowed; auto-merge to default branches should be a configurable option. For now, the maintainer directs merges" (answers in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).

## Why It Matters

Today the maintainer merges every pull request unless the group lets the steward merge (`guideline:merging-and-changes` § Who Merges). After open source each engine may merge its own pull requests (`decision:2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine`). Neither says when a merge to a default branch may happen without a person directing it.

## Context to Resume

- Where it came from: the maintainer's answers in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, 2026-12-15.
- Merging into an integration branch is allowed already, in the maintainer's words above; this item concerns default branches only. No record yet defines an integration branch in this engine.
- Any merge deletes its branch in the same command (`decision:2026-12-15-an-agent-that-merges-a-pull-request-deletes-its-branch-in-the-same-command`).
- **Defined target:** an option in `registry:steward-configuration-options` (or the kernel's, if every engine needs it) that turns on auto-merge to a default branch, off by default; the conditions an auto-merge waits for (every acceptance mark in, the review battery clean, checks passing); and who is told when it happens.
- **Known gap meanwhile:** the maintainer directs every merge to a default branch.
- **Open:** whether the option is the group's alone, as `other.pull_requests_merged_by` is; whether it belongs to the steward or to the kernel; what an integration branch is here, and who creates it.

## Intended Shape

A Decision on auto-merge, the option and its default, and the check the merging agent runs before it merges.
