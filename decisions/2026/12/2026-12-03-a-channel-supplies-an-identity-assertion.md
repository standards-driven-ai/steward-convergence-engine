---
decision_uuid: fc21f327-4842-4daf-b8d1-62f93fe6b51a
decision_slug: 2026-12-03-a-channel-supplies-an-identity-assertion
title: "A channel supplies an identity assertion with an assurance; a voice match is a claim"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [privacy]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A channel supplies an identity assertion with an assurance; a voice match is a claim

## Challenge Statement

A member may reach the steward by more than one way: a session in the harness today, an interface later, a chat workspace, a spoken setup. Each establishes who is speaking with a different strength, and some groups will let non-members interact in limited ways. A spoken setup may use local models that match a speaker's voice to a member, so that authentication and authorization can apply to what is said. How much each channel's identification is worth, and what an engine should make of a member's words relayed by the steward, is not yet stated anywhere.

## Decision

Each channel sits behind an adapter that writes an identity assertion with an assurance on every inbound message; a voice match yields `claimed`, never more. Authorization is by capability, checked by the tools, with step-up where a channel gives too little; guests are off by default; text from an unidentified sender is data; relayed words keep their origin; sensitive presentations stay off shared surfaces.

The rules: `guideline:channels-identity-and-presentation` § Channels and Identity.

## Rationale

Identity has to be stated with its strength, not as a yes or no, because channels differ in how well they know who is speaking, and the actions people take differ in how much certainty they need. Putting assurance on the message, and the least assurance on the capability, lets one rule serve every channel: weak channels stay useful for weak actions, and no channel's weakness reaches a strong one.

A voice can be imitated or replayed, and the digital identity guideline of the United States' standards institute does not accept a biometric as an authenticator by itself (sources and dates read in `backlog/spoken-and-multi-channel-steward-interaction.md`). A signed-in tool is the ordinary proof of identity everywhere else and is treated as proof here. Full confidence is therefore available for a tool whose authenticated session verifiably identifies the member, with the caveat that a breach of that sign-in can defeat it, and a protected spoken action is stepped up to such a tool, for example by a push notification. Words kept exactly as received, beside the steward's framing and written by the tools, are the member's and not the steward's paraphrase, so an engine can treat them as it would treat the member speaking to it. Relayed words kept word for word are received as the statement of whichever member provided them.

Guests are limited by default, and some limits hold whatever a group allows, because a group that lets non-members speak to its steward must not become a way for anyone to have its models create or present harmful content.

**When to revisit:** after speaker matching is tried in real rooms; when the kernel's member, grant and capability records exist.

## Options Considered

### An assertion with an assurance per message; the least assurance per capability (chosen)

**Advantages**

- One model for every channel; weak channels are usable for weak actions.
- A voice match is useful as a claim without ever guarding a strong action.
- Step-up lets a spoken request complete a protected action through a stronger surface.
- Authorization stays with the tools, never with a model.

**Disadvantages**

- Every capability needs a stated minimum.
- `verified` cannot detect a breach of the sign-in it relies on.

### A voice match authenticates above a confidence threshold

**Advantages**

- Hands-free for everything.

**Disadvantages**

- The weakest credential would guard the strongest actions.
- A voice can be imitated or replayed, and the digital identity guideline does not accept a biometric as an authenticator by itself.

### Only signed-in tools may reach the steward

**Advantages**

- Simple and strong: every message is `verified`.

**Disadvantages**

- No spoken or guest interaction at all, though many actions need little assurance.

## Consequences

- The assurance list and the capability minimums belong in the kernel beside its capability registry.
- The kernel's standard for engine messages says how an engine receives relayed words.
- The steward writes one presentation and each adapter renders it (`decision:2026-12-03-messages-to-members-follow-a-light-presentation-standard`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
