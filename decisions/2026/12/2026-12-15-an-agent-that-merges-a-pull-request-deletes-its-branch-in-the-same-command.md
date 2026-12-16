---
decision_uuid: 88317a4a-07be-4db3-aef2-84cc84bbab28
decision_slug: 2026-12-15-an-agent-that-merges-a-pull-request-deletes-its-branch-in-the-same-command
title: "An agent that merges a pull request deletes its branch in the same command"
record_schema_version: 1
scope: repository
decided_on: 2026-12-15
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests"}
related_paths: [guidelines/merging-and-changes.md]
---

# An agent that merges a pull request deletes its branch in the same command

## Challenge Statement

When an agent merges a pull request and deletes its branch in a separate step, the second step can be forgotten or cut short, and merged branches pile up on the remote, where they are mistaken for live work and invite commits that will never merge.

## Decision

An agent that merges a pull request deletes its branch in the same command: `gh pr merge N --merge --delete-branch`. The rule: `guideline:merging-and-changes` § Who Merges.

## Rationale

Doing both in one command leaves no state between them in which the branch is merged but still present. `gh pr merge` deletes the local and remote branch after the merge when given `--delete-branch` (`gh pr merge --help`, gh 2.93.0, read 2026-12-15).

**When to revisit:** when a repository needs a merged branch kept, such as one a release is cut from; when squash merging is turned on for a repository, which changes the merge flag, not the deletion.

## Options Considered

### Delete in the same command (chosen)

**Advantages**

- No merged branch is left behind; nothing to remember.

**Disadvantages**

- A branch another pull request is stacked on is deleted with it; that pull request must be retargeted first.

### Rely on the repository's setting to delete head branches automatically

**Advantages**

- Works whoever merges.

**Disadvantages**

- It is a per-repository setting that is easily left off, and is not under the agent's control.

## Consequences

- `guideline:merging-and-changes` § Who Merges states the command.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
