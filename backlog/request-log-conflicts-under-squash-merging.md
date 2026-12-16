---
backlog_item_uuid: 35419b24-2b4a-4dfa-bd3c-0010db4792ab
backlog_item_slug: request-log-conflicts-under-squash-merging
title: "The request log's side branch conflicts when squash merging is on"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "Before squash merging is turned on for the group workspace, or when Change trailers are built"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d, record_title: "The request log goes on a side branch per request, merged with the request's other pull requests"}
  - {record_kind: decision, record_uuid: e5e3daad-7dd6-4c9f-b7f7-8bd3a66fe0a0, record_title: "Squash merges are off by default, set when the steward is initialized"}
---

# The request log's side branch conflicts when squash merging is on

## What

The request log's side branch, `request-log/<request_uuid>`, conflicts with squash merging. The request log's pull request always merges by a merge commit, squash merging on or off (`guideline:merging-and-changes` § Squash Merging), so that every host's history is kept, while a group may turn squash merging on for the repository. The review battery of 2026-12-09 raised decision-retrospective advisories that the two rules meet badly (`guard-log/2026-12-09-1320-steward-routing-online-01a25b02-cb32-771a-8ce9-5f5bffb9e09d.yaml` and `guard-log/2026-12-09-1330-steward-routing-online-01a25b02-cfae-71f6-9c82-c1cf063db7b4.yaml`, on `decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request` § Decision).

## Why It Matters

If the group workspace has squash merging on, either the request log's pull request is squashed, losing each host's commits and the one-event-per-commit history, or the rule that it always merges by merge commit cannot be held by the repository's settings. GitHub lets a repository enforce one merge method by enabling only that one ("About merge methods on GitHub", GitHub Docs, https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github, read 2026-12-15). A ruleset can require a merge type of merge, squash or rebase for the branches it targets ("Available rules for rulesets" § Require a pull request before merging, GitHub Docs, https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets, read 2026-12-15). Both work by the branch a pull request merges into, and the request log's pull request merges into the same default branch as every other, so neither can single it out.

## Context to Resume

- Where it came from: the review battery's advisories of 2026-12-09, raised again in the maintainer's steward request of 2026-12-15 (request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).
- **Defined target:** a rule and its mechanism under which the request log keeps every event and every host's history whatever the workspace's merge setting. Candidates: allow merge commits in the group workspace alongside squash for the request log's pull requests only; or let Change trailers absorb it, since the maintainer's rulings in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245` give each commit its Change's trailer and a clean merge commit none (rulings C5 and C6, their Decisions drafted in the kernel's Change-support pull request, convergence-engine-kernel #17 (branch `kernel/change-support`), an open draft when read on 2026-12-16), and the request log's commits could carry a request-log trailer the squash check accepts.
- **Known gap meanwhile:** groups keep squash merging off for the group workspace (the default, `decision:2026-11-27-squash-merges-are-off-by-default`); nothing refuses turning it on.
- **The advisories' text:** the guard log keeps only the start of each advisory, so their full wording is not on record.
- **Trigger:** before squash merging is turned on for any group workspace, or when Change trailers are built, whichever comes first.

## Intended Shape

A Decision on how the request log merges under squash, the setting or check that holds to it, and the guideline sentences in `guideline:merging-and-changes` § Squash Merging and `guideline:reception-and-the-request-log` § The Request Log brought into one statement.
