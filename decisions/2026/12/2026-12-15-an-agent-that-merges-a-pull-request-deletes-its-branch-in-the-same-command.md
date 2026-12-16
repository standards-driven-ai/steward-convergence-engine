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

An agent that merges a pull request deletes its branch in the same command: `gh pr merge N --merge --delete-branch` for a merge commit, with `--rebase` or `--squash` in place of `--merge` where `guideline:merging-and-changes` § Squash Merging gives that method. The rule: `guideline:merging-and-changes` § Who Merges.

## Rationale

Doing both in one command leaves no state between them in which the branch is merged but still present. `gh pr merge` deletes the local and remote branch after the merge when given `--delete-branch`, and takes `--merge`, `--rebase` or `--squash` for the method (`gh pr merge --help`, gh 2.93.0, as read by the session that drafted this record).

**When to revisit:** when a repository needs a merged branch kept, such as one a release is cut from; when the rule is wanted in every engine, not only where this guideline applies (then it belongs to the kernel or the standards repository).

## Options Considered

### Delete in the same command (chosen)

**Advantages**

- No merged branch is left behind; nothing to remember.

**Disadvantages**

- A pull request based on the deleted branch has to be based elsewhere; what GitHub does with it is not checked here. TODO(verify)

### Rely on a repository setting that deletes merged branches

**Advantages**

- Works whoever merges, where a repository has such a setting turned on. TODO(verify): GitHub's setting and its default.

**Disadvantages**

- A repository's setting is not under the merging agent's control, so the rule would hold only where someone turned it on.

### Fix the merge method to a merge commit everywhere

**Advantages**

- One command to remember.

**Disadvantages**

- It contradicts `guideline:merging-and-changes` § Squash Merging, which allows a rebase with squash merging off and squashing where a group turns it on.

## Consequences

- `guideline:merging-and-changes` § Who Merges states the command, with the method § Squash Merging gives.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
