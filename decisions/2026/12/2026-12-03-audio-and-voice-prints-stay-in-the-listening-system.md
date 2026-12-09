---
decision_uuid: fc40a77b-f904-40ad-84f6-4f951d042c93
decision_slug: 2026-12-03-audio-and-voice-prints-stay-in-the-listening-system
title: "Audio and voice prints stay in the listening system"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [privacy]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Audio and voice prints stay in the listening system

## Challenge Statement

A spoken setup hears everyone in a room, and matching a voice to a member needs a stored profile of that voice. Both are personal data of the most sensitive kind this project would meet. The project's rule is that personal data never enters an engine, the kernel or the standards repository; nothing yet said where audio and voice profiles may be.

## Decision

Audio and voice profiles stay on the group's own hardware in the listening system; the steward receives only text and an identity assertion, for speech addressed to it by name. Voices are enrolled only with consent, and a guest's never.

The rules: `guideline:channels-identity-and-presentation` § Audio and Voice Prints.

## Rationale

The most sensitive data should travel the least. The steward needs to know what was said and who probably said it, not how it sounded. Keeping sound where it was captured means a mistake in any repository cannot expose it. The law on such data differs by place and has not been researched; this Decision sets the project's own floor.

**When to revisit:** when a group in a jurisdiction with specific rules adopts a spoken setup; if a channel is proposed that cannot transcribe locally.

## Options Considered

### Sound stays where it is captured; text and an assertion travel (chosen)

**Advantages**

- The most sensitive data never reaches the project's records, so no repository mistake can expose it.
- Non-members heard in a room are never recorded beyond the listening system.
- Consent to enrolment stays with each member and can be withdrawn.

**Disadvantages**

- The steward cannot re-hear a doubtful transcription; a mishearing is caught by restating or by the announcement of its placement.

### Keep audio with the request for later checking

**Advantages**

- A misheard request can be checked against the recording.

**Disadvantages**

- Recordings of a room, including non-members, in the group's record.

## Consequences

- A channel adapter that cannot keep sound local does not conform.
- A misheard request is caught by restating it, where the group has that on, or by the announcement of its placement (`decision:2026-12-03-reception-places-every-inbound-message`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
