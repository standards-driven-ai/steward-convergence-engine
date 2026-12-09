---
decision_uuid: 253f553a-576e-445f-94b0-675a2291bf86
decision_slug: 2026-12-03-messages-to-members-follow-a-light-presentation-standard
title: "The steward's messages to members follow a light presentation standard, unchecked by default"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [documentation]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward's messages to members follow a light presentation standard, unchecked by default

## Challenge Statement

What the steward says to a member, what it includes and how it says it, decides whether a member can rule on something quickly or must dig. The directions for how agents write to a member are not an author's voice, which the Writing engine serves: they govern how information is presented to a member, especially when raising something to rule on. Checking every message the way the Writing engine checks a piece for readers would slow every reply, and with many messages in a working session that cost adds up quickly.

## Decision

The steward's messages to members follow a light presentation standard, a kernel default each group selects or replaces, separate from the Writing engine's standards. Checks are off by default; one presentation is rendered by each channel.

The rules: `guideline:channels-identity-and-presentation` § Presenting Messages to Members.

## Rationale

A message to a member is read once, in the moment, and waiting minutes for a review battery on it would cost more than a lapse does. Guidelines with optional fast checks keep it quick; an audit afterwards finds where it fails without slowing any reply. A kernel default gives every group a working standard from the start, which any group can replace.

The perspective is that presentation is about how information reaches a member, not about voice, so it needs guidance, not the Writing engine's assurance. Running the full battery on chat output would bring a working session's iterations to a halt. Model checks could add minutes to every response, so they are recommended against; if full guardrails could run in about a second at low cost, that position would shift. Closed questions alone are fast enough to be a reasonable opt-in. Recording the conditions where the standard broke down shows whether lapses follow the session's state, such as a full context, and so what to fix.

**When to revisit:** when full guardrails can run in about a second at low cost; if audits show the standard is often not applied.

## Options Considered

### A light standard, unchecked by default, with opt-in checks (chosen)

**Advantages**

- No delay on a reply, so a session's iterations keep their pace.
- A group can tighten it with closed questions or, against advice, model checks.
- A kernel default gives every group a working standard that any group can replace.
- Audits after a request show where and under what conditions it breaks down.

**Disadvantages**

- A lapse is found after the fact, if at all.

### The Writing engine's standards and battery on every message

**Advantages**

- The strongest assurance of voice.

**Disadvantages**

- Minutes per reply, which would grind a working session to a halt.
- Applies an author's voice to text that is about presenting information, not about voice.

### No standard for messages to members

**Advantages**

- Nothing to maintain.

**Disadvantages**

- Each session presents differently, so a member must dig to rule on something.
- Nothing to audit against.

## Consequences

- The opt-ins join the options a group can set (`decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
