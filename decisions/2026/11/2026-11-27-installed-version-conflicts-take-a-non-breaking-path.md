---
decision_uuid: 792bf858-e596-4475-a414-94ae9d3dedb0
decision_slug: 2026-11-27-installed-version-conflicts-take-a-non-breaking-path
title: "Installed-version conflicts take a non-breaking upgrade path, or come to the group as options"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Installed-version conflicts take a non-breaking upgrade path, or come to the group as options

## Challenge Statement

A steward installs engines, the kernel and standards packages, each pinned to a version. An engine may need a version another installed engine cannot accept. Something has to decide what happens then: the steward alone, or the group, and with what information.

## Decision

The steward takes an upgrade path that breaks nothing installed; with no clear path, or when the group's configuration asks, it presents the options to the group and waits. Pin updates are a separate process, never made by parallel agents.

The rules: `guideline:initialization-and-installs` § Installed-Version Conflicts.

## Rationale

The aim is to ask a group only the questions it alone can answer. A non-breaking upgrade is the choice nearly every group would make, so making it without asking saves the group a question with an obvious answer. A conflict without such a path involves trade-offs that depend on what the group values, so the steward lays them out and the group decides. Always asking would show the group every change but spend its attention on questions that have only one sensible answer; groups that want that can still have it through advanced configuration.

Keeping pin updates to one separate process, rather than letting many parallel agents each move a pin, keeps two agents from moving the same pin in different directions, and rechecking in-flight work after an update keeps work started on old pins from merging unchecked against new ones.

**When to revisit:** if non-breaking upgrades taken automatically are found to change results a group relied on.

## Options Considered

### Take a non-breaking path; otherwise present options (chosen)

**Advantages**

- No question when the answer is clear; the group decides when it is not.
- Each conflict that reaches the group comes with its options and trade-offs, so the group can decide without research of its own.
- A group that wants to see every upgrade can turn that on as advanced configuration.

**Disadvantages**

- The steward must judge reliably whether a path breaks anything, from versions and declared breaking changes.

### Always ask

**Advantages**

- The group sees every change.

**Disadvantages**

- Questions with obvious answers, which spend the group's attention for nothing; kept as advanced configuration for groups that want it.

## Consequences

- Releases need to declare breaking changes, so the steward can tell a non-breaking path from a breaking one. Breaking changes to shared result kinds would do well to carry a migration script or plan.
- Upgrades still observe the install wait (`decision:2026-11-27-installs-wait-fourteen-days-except-a-first-install`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
