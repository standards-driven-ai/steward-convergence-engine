---
decision_uuid: 85afb468-9423-43f6-a016-2d3cd9ed0bea
decision_slug: 2026-11-25-a-change-needed-elsewhere-reaches-its-repository-through-the-steward
title: "A change needed in another repository reaches it through the steward"
record_schema_version: 1
scope: repository
decided_on: 2026-11-25
concerns: [repository-structure, change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A change needed in another repository reaches it through the steward

## Challenge Statement

An engine at work sometimes finds that a change is needed in another repository: the kernel, the standards layer, another engine. `decision:2026-11-27-engines-coordinate-only-through-the-steward` forbids engines from asking each other directly, and the repository may not be on the machine at all.

## Decision

A change an engine finds is needed in another repository reaches it through the steward, which passes it where it belongs or opens an issue there.

The rules: `guideline:routing` § A Change Needed in Another Repository.

## Rationale

A cross-repository change is one more kind of need, and needs go through the steward. One path for cross-repository requests keeps engines unaware of each other and lets the steward track every request to its end, wherever it lands: the kernel, the standards layer or any other repository. An issue reaches a repository nobody has cloned, so a request is never stuck because the repository is not local. An engine editing or filing in the other repository itself would be faster for one change, but it would break the hub rule and leave the request untracked.

**When to revisit:** if a repository's owner wants requests by another channel.

## Options Considered

### Through the steward, with issues for remote repositories (chosen)

**Advantages**

- Every request is tracked to its end.
- Engines never address each other.
- Reaches a repository that is not on the machine, through an issue.

**Disadvantages**

- One more step for the steward.

### The engine edits or files in the other repository itself

**Advantages**

- Faster for one change.

**Disadvantages**

- Breaks the rule that only the steward coordinates.
- Requests go untracked.
- The engine must know where each kind of change belongs and have the repository at hand.

## Consequences

- The kernel's repository-routing guidance says where each kind of change belongs; the steward follows it.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
