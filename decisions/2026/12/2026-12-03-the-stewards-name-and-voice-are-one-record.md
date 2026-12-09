---
decision_uuid: 64d21bb6-29b8-497e-b983-9e55d3ca3c72
decision_slug: 2026-12-03-the-stewards-name-and-voice-are-one-record
title: "The steward's name and voice are one record in the group workspace"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [repository-structure]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward's name and voice are one record in the group workspace

## Challenge Statement

A person addresses the steward by name. The group picks the name at initialization and an authorized member may change it at any time, and the name is the same in every channel but the dedicated interface. The steward also has a written voice each group chooses and, where a group speaks to it, a spoken voice, which may be brought by the group, prompted with tools, or made from someone's recordings. `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` lists what initialization sets and has no place for these.

## Decision

One record in the group workspace holds the steward's name, written voice and spoken voice, set at initialization with defaults. The tools check a proposed name; the name proves no identity; a spoken voice made from a person's recordings carries evidence of consent; changing the record takes a capability at the strongest assurance.

The rules: `guideline:channels-identity-and-presentation` § The Steward's Name and Voice.

## Rationale

The steward should be one recognizable party to a group, whichever channel a member uses, so its name is defined in one place. One record means every channel adapter reads the same name, and a change is made once. A spoken name is more than a setting: in one voice system a new name is a wake-word model to train, so the record must be able to say where the name is in effect. A spoken voice made from a real person's recordings uses that person's likeness, so the record carries evidence of consent, and the project's own tools prompt for it whenever they make such a voice. The word "steward" is kept although a launch harness uses the same word, because the two are in different scopes.

**When to revisit:** when a second channel is added; when the kernel's capability registry exists.

## Options Considered

### One record, each channel reporting when it has followed (chosen)

**Advantages**

- One place to change; every channel reads the same name.
- Honest about channels that lag, such as a wake word that must be retrained.
- Holds the voices and the evidence of consent beside the name.

**Disadvantages**

- A name may differ between channels for a while.

### A name per channel

**Advantages**

- Each channel is always consistent with itself.

**Disadvantages**

- The same steward answers to different names, so it is no longer one recognizable party.
- A change of name must be made once per channel.

## Consequences

- Initialization asks for the name and offers defaults for both voices.
- A new capability is needed in the kernel, to change the steward's name and voice.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
