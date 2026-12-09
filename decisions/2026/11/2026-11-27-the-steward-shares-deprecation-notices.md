---
decision_uuid: 65aa5c15-f328-4d10-8e03-56808f99d393
decision_slug: 2026-11-27-the-steward-shares-deprecation-notices
title: "The steward shares a deprecation notice when an installed engine's release carries one"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward shares a deprecation notice when an installed engine's release carries one

## Challenge Statement

When an engine, package or kind is to be retired, a deprecation notice is given well in advance and embedded in the releases that follow the decision to retire it. A notice nobody reads gives a group no time to prepare.

## Decision

When a release of something installed carries a deprecation notice, the steward tells its group once, saying what the notice states, and records that it did.

The rules: `guideline:initialization-and-installs` § Deprecation Notices.

## Rationale

A deprecation notice exists to give a group time to prepare, and it only does that if someone in the group reads it. The steward already reads every installed release, so it sees a notice before anyone else in the group would. Sharing it once, when it first appears, delivers the advance warning the notice was written to give; leaving it in release notes would mean most groups learn of a retirement when it happens. Recording what has been shared keeps the same notice from arriving with every later release that still carries it.

**When to revisit:** if notices become frequent enough that a group wants them batched.

## Options Considered

### Share once, when it appears (chosen)

**Advantages**

- Timely: the group hears as soon as any release carries the notice.
- No repetition with later releases that carry the same notice.

**Disadvantages**

- The steward must track which notices it has shared.

### Leave notices in the release notes

**Advantages**

- Nothing to build.

**Disadvantages**

- Few people read release notes, so a group learns of a retirement when it happens, with no time to prepare.

## Consequences

- Release metadata needs a machine-readable place for deprecation notices.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
