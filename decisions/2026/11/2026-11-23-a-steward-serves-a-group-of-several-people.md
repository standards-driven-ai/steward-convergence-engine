---
decision_uuid: 8880d096-1d7d-449d-aa99-c7dfeb430d36
decision_slug: 2026-11-23-a-steward-serves-a-group-of-several-people
title: "A steward serves a group of several people, from major version 1"
record_schema_version: 1
scope: repository
decided_on: 2026-11-23
concerns: [repository-structure]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A steward serves a group of several people, from major version 1

## Challenge Statement

The first steward serves one person on one machine. A group may have several people, and a group may itself include an organization. If the first design assumes one person, adding a second later means a rewrite; if it builds for several people at once, it builds what nobody can yet test.

## Decision

A steward serves a group of several people, supported in major version 1 and anticipated in the design now; it may act as the group's agent where an agent can, and an organization in a group decides through people it delegates.

The rules: `guideline:initialization-and-installs` § The Group.

## Rationale

The aim is to take on several people early without building blind. The only reason to wait past the first iteration is that it is tested by one person, so anything built for a second person would go untested. Designing the records for several people now, and keeping that case in mind in every choice, costs little and keeps the design from drawing itself into a corner that a rewrite would have to undo. Building it fully from the first iteration would gain readiness and lose the ability to test what was built.

Where an agent can be considered to act for someone in a legal sense at all, the steward acting as the group's agent fits what it already does. An organization that belongs to a group cannot speak for itself, so it decides through the people it delegates, which the member and grant records already allow.

**When to revisit:** when a second person joins a group.

## Options Considered

### One person first, several people designed for (chosen)

**Advantages**

- Nothing untestable is built early.
- The schema anticipates several people, so no rewrite is needed later.
- Several people arrive early, in major version 1, rather than being deferred indefinitely.

**Disadvantages**

- Some fields exist before anything uses them.

### Several people from the first iteration

**Advantages**

- Ready at once.

**Disadvantages**

- Built before anyone can test it, since the first iteration has one tester.

### One person only, extended later

**Advantages**

- The smallest first design.

**Disadvantages**

- Corners the schema, so adding a second person later means a rewrite.

## Consequences

- Members and grants (`decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace`) already allow several members.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
