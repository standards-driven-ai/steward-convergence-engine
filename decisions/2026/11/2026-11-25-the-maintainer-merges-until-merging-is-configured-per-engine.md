---
decision_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d
decision_slug: 2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine
title: "The maintainer merges for now; after open source each engine may merge its own pull requests"
record_schema_version: 1
scope: repository
decided_on: 2026-11-25
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The maintainer merges for now; after open source each engine may merge its own pull requests

## Challenge Statement

`decision:2026-11-27-one-pull-request-per-request-per-repository` has the steward merge engine branches into a request's pull request, and merge that pull request where configured. Who merges into a repository's main line changes as the project moves from one maintainer to open source and then to general use, when most people using it will not know git at all.

## Decision

The maintainer merges every pull request until open source; after that, whether agents merge is configurable per engine, and at general availability merging by hand is not the default.

The rules: `guideline:merging-and-changes` § Who Merges.

## Rationale

Who merges should follow the trust each stage has earned and the people each stage serves. While the foundation is laid, a person reviewing each merge catches what checks do not yet cover, and merging by hand has worked smoothly across hundreds of pull requests, so it costs little to keep. Once engines are released and their checks mature, a per-engine setting lets each group decide how much to trust each engine.

At general availability the audience changes. Where git is a group's store, it should be invisible: people speak to the agents and share a decision if need be, and should not have to know a code host exists, sign in to it or merge pull requests, which would intimidate many people. So merging by hand stops being the default. Agents merging from the start would remove the wait on a person, but nothing has yet proved the checks sufficient to go without one.

**When to revisit:** at open source and at general availability, when the defaults change.

## Options Considered

### The maintainer now, per-engine setting after open source, no hand merging at general availability (chosen)

**Advantages**

- Matches the trust each stage has earned.
- Merging by hand has worked smoothly at the current scale, so keeping it for now costs little.
- General users never meet git, a code host or a pull request.

**Disadvantages**

- The maintainer reviews every merge until open source.

### Agents merge from the start

**Advantages**

- No waiting on a person.

**Disadvantages**

- Nothing has yet proved the checks sufficient to go without a person's review.

## Consequences

- The merge setting joins the options a steward sets at initialization (`decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
