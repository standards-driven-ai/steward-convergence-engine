---
decision_uuid: 25c1feeb-c343-478b-b3f9-f8e2dde6d196
decision_slug: 2026-11-27-installs-wait-fourteen-days-except-a-first-install
title: "Releases wait fourteen days before install, except a first install and announced security patches"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Releases wait fourteen days before install, except a first install and announced security patches

## Challenge Statement

Most compromised releases are caught and withdrawn within days, and a signing-key compromise could make even an official release harmful. A minimum release age protects against both, but applied without exception it would make a new group wait before it could start, and it would hold back a fix for a security problem while that problem stays open.

## Decision

A release is installed once it is at least 14 days old, a configurable period, except a first install and a publicly announced security patch signed off by a member. The steward says when it holds a release back and when it becomes eligible.

The rules: `guideline:initialization-and-installs` § Release Age.

## Rationale

The wait exists to protect what already works. An installed version already serves the group, so waiting 14 days for a new one costs little and gives the wider world time to find a bad release or a compromised signing key. Official releases are not exempt, because a signing-key compromise is exactly the case where an official release is the harmful one.

The two exceptions are where waiting stops protecting anything. A first-time installer has nothing installed to protect and would gain nothing but delay, so the wait would only stop a new group from starting. A security fix is the reverse case: waiting 14 days on a fix for a problem that affects the group can be a major security risk in itself, working against the very interest the wait serves. A major security patch is usually publicized by its source, so a release that claims to be one with nothing saying what it fixes may be something malicious posing as a patch; requiring the announcement, and a member's sign-off on each early install, keeps the exception from becoming the attack path.

Against a single rule of always waiting, this costs some protection on first installs; against never waiting, it keeps protection where something is installed. Making the period and the default a setting lets a group that weighs these differently choose otherwise.

**When to revisit:** if a compromised release reaches groups through the first-install or security-patch exception.

## Options Considered

### A 14-day default with first-install and announced-security-patch exceptions (chosen)

**Advantages**

- Protects installed groups against compromised releases, including a compromised signing key.
- Does not stall a new group, which has nothing installed to protect.
- Lets an urgent, announced security fix through, with a member's sign-off.
- A patch with no announcement from its source is treated as suspect rather than trusted.

**Disadvantages**

- A first install takes a release before the period has tested it.
- Each early security install needs a member's sign-off.

### Always wait, even on first install and for security patches

**Advantages**

- One rule, with no exception to abuse.

**Disadvantages**

- A new group cannot start until a release ages.
- A known security problem stays open for the whole period, which can be a greater risk than the release itself.

### Never wait for official releases

**Advantages**

- Fastest upgrades.

**Disadvantages**

- No protection against a compromised signing key, which is the case where an official release is the harmful one.

## Consequences

- The steward needs a release's publication date and a way to recognize a security patch with a public announcement.
- An engine fix found mid-request may still be pinned as an unmerged commit during the wait, extending the kernel's existing precedent.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
