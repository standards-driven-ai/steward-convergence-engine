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

- A pull request based on the deleted branch is moved to another base. GitHub retargets it: "If you delete a head branch after its pull request has been merged, GitHub checks for any open pull requests in the same repository that specify the deleted branch as their base branch", and changes their base to the merged pull request's base ("Merging a pull request" § About pull request merges, GitHub Docs, https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/merging-a-pull-request, read 2026-12-15). The page does not say whether a deletion by `--delete-branch` is treated otherwise; ST-Q11, a question to the maintainer in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, asks whether to test it.

### Rely on a repository setting that deletes merged branches

**Advantages**

- Works whoever merges, where a repository turns on GitHub's **Automatically delete head branches** setting ("Managing the automatic deletion of branches", GitHub Docs, https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches, read 2026-12-15). That page does not state the setting's default.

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
