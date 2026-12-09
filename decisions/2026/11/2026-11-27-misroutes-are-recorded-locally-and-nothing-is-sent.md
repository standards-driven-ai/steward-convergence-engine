---
decision_uuid: 084cd483-12ee-4a30-a75a-f029fdc8ae5d
decision_slug: 2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent
title: "Misroutes are recorded locally by default, and nothing is sent unless the group opts in"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [privacy]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Misroutes are recorded locally by default, and nothing is sent unless the group opts in

## Challenge Statement

Routing has to prove reliable, and a steward improves only from evidence of where it went wrong. Some of that evidence costs nothing to keep. The kernel's Decision "Measurement that costs tokens or time is an advanced opt-in" (decision_uuid 256900df-9fc1-4c6c-a2c8-37aae6f5a225) rules for every engine that lightweight measures are recorded locally by default, nothing is sent anywhere by default, and a steward may invite a group to share anonymous activity. This Decision records which measures the steward keeps and when it invites sharing.

## Decision

Misroutes and merge-conflict bottlenecks are recorded locally by default, and nothing is sent anywhere unless the group opts in to sharing anonymous routing activity.

The rules: `guideline:routing` § Misroutes and What Is Sent.

## Rationale

Two concerns pull in different directions: the steward needs evidence to improve, and a group's activity is its own. Misroutes and merge conflicts cost nothing to record and are exactly the evidence that shows whether routing and integration are improving, so keeping them is the default. Keeping them on the group's own machine, and sending nothing unless asked, keeps the group's activity private by default. Sending anonymous activity by default would gather evidence across groups sooner, but it would send something out without consent, which the kernel's measurement Decision rules out for every engine. An invitation, made only when the steward is actually struggling, lets routing improve from real use with the group's consent and only when there is a reason to ask.

**When to revisit:** if anonymous sharing proves necessary and no group opts in.

## Options Considered

### Local by default, invited opt-in sharing (chosen)

**Advantages**

- Evidence is always there, at no cost in tokens or time.
- Nothing leaves the group's machine without consent.
- The invitation comes only when the steward meets routing challenges, so a group is not asked without reason.

**Disadvantages**

- Improvement across groups depends on groups opting in.

### Send anonymous routing activity by default

**Advantages**

- More evidence, from more groups, sooner.

**Disadvantages**

- Sends a group's activity out without its consent, against the kernel's rule that nothing is sent by default.

## Consequences

- The routing test corpus and local misroute records are the steward's evidence for its public release condition (`backlog/public-release-condition.md`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
