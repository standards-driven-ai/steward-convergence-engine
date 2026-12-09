---
decision_uuid: df74ec28-5019-4e34-a20e-e3e8b9995611
decision_slug: 2026-11-27-one-pull-request-per-request-per-repository
title: "One pull request per request per repository, merged by the steward as engines report ready"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# One pull request per request per repository, merged by the steward as engines report ready

## Challenge Statement

The steward always works through pull requests, bundling a request's related commits into one and merging automatically where configured. A request often needs several engines writing into the same repository. Strictly one engine per pull request would queue engines behind one another's merges; several engines on one branch would collide. Either way, merge conflicts cost time that nobody currently measures, so nobody can tell whether the arrangement is improving.

## Decision

Each request has one pull request per repository it changes. Each engine works on its own branch, which the steward integrates into the request branch by rebase and fast-forward as soon as the engine reports ready; conflicts go back to the owning engine and are recorded; approval is per Change, so an approved Change may move whole into its own pull request; automatic merging is configurable per engine.

The rules: `guideline:merging-and-changes` § One Pull Request per Request per Repository.

## Rationale

Three aims shape this: keep engines working rather than waiting, keep conflicts few, and give a reviewer one place to look for a request. One pull request per request per repository serves the last: the request's commits stay together and a reviewer sees the whole of it in one place. Separate branches in separate worktrees let engines work in parallel without colliding, and integrating each branch as soon as it is ready avoids the queue that one pull request per engine would cause, where each engine's merge waits on the one before. Keeping each branch current with the request branch keeps conflicts small and early.

Conflicts will still happen, so they are recorded. Recording each one, with the time it cost, turns a source of delay into a measure that shows whether the arrangement is improving and where a different split of work would pay.

Integration is by rebase and fast-forward, which gives every commit a new SHA and keeps its `Change-UUID` trailer; that is why a Change is linked to its commits by trailer and SHAs are never stored. Approval belongs to the Change, not the pull request, so a Change can move to another pull request without being approved again, which is what lets an approved upstream Change merge early when others are waiting on it.

The steward routes and verifies; it does not author. A Change's commits are its engine's work, so a paths file that no longer matches after a rebase goes back to that engine, as a conflict does, rather than being patched by the steward. Writing under another engine's Change would blur who made it and why.

**When to revisit:** if conflict records show one repository or pair of engines conflicting often enough that a different split of work would pay.

## Options Considered

### One pull request per request per repository, engine branches integrated as ready (chosen)

**Advantages**

- Engines work in parallel on their own branches; nobody waits for another engine to merge.
- One review surface per repository for the whole request, with a linear history.
- Conflicts are measured, not just suffered, so improvement can be shown.
- Each Change stays its engine's own work, and its approval travels with it.

**Disadvantages**

- The steward must integrate and rebase, and return conflicts to their owners.
- A rebase that changes a Change's paths, where squash is on, sends the work back to its engine, as a conflict does.
- An early merge gives one request a second pull request in that repository.

### One pull request per engine

**Advantages**

- Each pull request has one owner.

**Disadvantages**

- Merges queue behind one another, so engines wait instead of working.
- A reviewer sees one request in several places.

### All engines on one shared branch

**Advantages**

- No integration step.

**Disadvantages**

- Engines collide while working.
- No clean way to return a conflict to its owner, since every engine's work is mixed on one branch.

## Consequences

- The steward needs a measure for merge-conflict bottlenecks from its first integration; it is recorded locally (`decision:2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent`).
- How a pull request merges into the default branch is set by `decision:2026-11-27-squash-merges-are-off-by-default`. Engine branches are always integrated by rebase and fast-forward, as above.
- The steward commits nothing under an engine's Change; a paths file that fails the gate after a rebase is the engine's to fix.
- An early merge is the one case where a request has two pull requests in a repository.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
