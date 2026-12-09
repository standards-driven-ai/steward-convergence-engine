---
backlog_item_uuid: 561d662d-1c03-4747-95bc-9526ab08d729
backlog_item_slug: spoken-and-multi-channel-steward-interaction
title: "Spoken and multi-channel interaction with the steward, through standards other systems can meet"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-12-03
discovered_by: "A steward engine session, 2026-12-03"
trigger: "When a second channel beyond the dedicated interface is wanted, or a group asks to speak to its steward"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: fc21f327-4842-4daf-b8d1-62f93fe6b51a, record_title: "A channel supplies an identity assertion with an assurance; a voice match is a claim"}
  - {record_kind: decision, record_uuid: fc40a77b-f904-40ad-84f6-4f951d042c93, record_title: "Audio and voice prints stay in the listening system"}
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
  - {record_kind: decision, record_uuid: 64d21bb6-29b8-497e-b983-9e55d3ca3c72, record_title: "The steward's name and voice are one record in the group workspace"}
---

# Spoken and multi-channel interaction with the steward, through standards other systems can meet

## What

Beyond the planned interface, the maintainer described on 2026-12-03 an optional spoken setup (microphones and speakers, optionally screens, across one or more areas) and other channels such as a chat workspace. A person addresses the steward by name, then makes a request, adds to one, asks what is waiting on them, or asks for something to be shown on a screen. The project builds the interface; for the rest it writes standards that other systems can meet. Local models turn speech into text before the steward sees it and match the speaker's voice to a member.

## Why It Matters

A request that can be spoken or typed in chat does not arrive already inside a request, already attributed to a signed-in person, or in a private place. If the steward's records assume all three, every channel after the first forces a redesign. Kept behind an adapter interface, a channel is an addition.

## Context to Resume

From a consideration of 2026-12-03. The rules are now draft Decisions: `decision:2026-12-03-a-channel-supplies-an-identity-assertion`, `decision:2026-12-03-audio-and-voice-prints-stay-in-the-listening-system`, `decision:2026-12-03-reception-places-every-inbound-message`, `decision:2026-12-03-the-stewards-name-and-voice-are-one-record` and `decision:2026-12-03-messages-to-members-follow-a-light-presentation-standard`. The maintainer also ruled on 2026-12-03 that no interface is built before launch (the maintainer runs the steward through the harness until then), that the foundation must need no change for these goals, and that the spoken trials wait here unless they help today's foundation. What follows is what the Decisions do not hold: defaults to confirm, what outside systems offer, and the trials.

### The seam: a channel adapter

Defined in `decision:2026-12-03-a-channel-supplies-an-identity-assertion`: receive, present, describe; no model in an adapter. Inbound messages then pass reception.

### Identity, authentication and authorization

The assertion, the assurance list and the rule that a voice match is a claim are in `decision:2026-12-03-a-channel-supplies-an-identity-assertion`. Sources behind that rule:

- The United States' standards institute's digital identity guideline: "A biometric characteristic is not recognized as an authenticator by itself" (pages.nist.gov/800-63-4/sp800-63b.html, read 2026-12-03; its fuller rules on biometrics were returned as a summary and must be re-read before being cited).
- Open software clones a voice from a sample recording (github.com/coqui-ai/TTS, read 2026-12-03).

**Proposed defaults for the least assurance per action**, approved in principle by the maintainer on 2026-12-03 and to be shown again after the trials below:

| Action | Least assurance |
| --- | --- |
| Hear or see non-sensitive status | `none`, if the group allows guests anything at all |
| Make a new request; add to one's own request | `claimed` |
| Hear one's own open questions on a private surface | `claimed` |
| Answer a question; amend or cancel an ask | `verified` |
| Change the steward's name or voice; change members or grants; anything that signs | `verified-fresh` |

A protected spoken action can be confirmed by a notification to the member's own device, as the maintainer suggested.

### Output

One presentation, rendered per channel; sensitive content kept off shared surfaces (`decision:2026-12-03-a-channel-supplies-an-identity-assertion`, `decision:2026-12-03-messages-to-members-follow-a-light-presentation-standard`). Repeating a spoken request back is a group's option (`decision:2026-12-03-reception-places-every-inbound-message`). Showing something on a screen means presenting a reference the surface opens, such as a report served by the project's interface once it exists.

### Privacy

`decision:2026-12-03-audio-and-voice-prints-stay-in-the-listening-system`. The law on biometric data differs by place and has not been researched.

### What one existing system offers (Home Assistant, read at its own documentation on 2026-12-03)

- A voice pipeline of wake word, speech to text, a conversation agent, and text to speech; "Assist can run entirely on your own hardware" (home-assistant.io/voice_control/voice_remote_local_assistant).
- A third party can supply the conversation agent, which "receives what someone typed or said, and returns a response"; it receives the text, a conversation identifier, a device and a satellite, and no user identity (contributors.home-assistant.io/core/entities/conversation).
- "a voice satellite isn't signed in to a user account" (home-assistant.io/voice_control).
- Speaker identification and showing content on a screen are not documented on the pages read.
- The Wyoming protocol "connects external voice services to Home Assistant" (home-assistant.io/integrations/wyoming).

### Open models (read at each project's own page on 2026-12-03)

- Whisper: speech recognition, MIT licensed (github.com/openai/whisper).
- Piper: "A fast and local neural text-to-speech engine", GPL-3.0, with voice licences documented separately and a guide to training new voices, neither read (github.com/OHF-Voice/piper1-gpl).
- SpeechBrain's ECAPA model: speaker verification by cosine distance between embeddings, Apache 2.0, 0.80% equal error rate on a clean benchmark; no figure for room conditions (huggingface.co/speechbrain/spkrec-ecapa-voxceleb).

### Standards, the project's tools, third parties

| Kind | What |
| --- | --- |
| Standards the project writes | The inbound message and outbound presentation; the identity assertion and assurance list; a small set of steward intents an outside system can match itself (what is waiting on me, show a named thing, answer a pending question); the presentation standard and its spoken register; the privacy rules; a conformance list for adapters |
| Tools the project builds | Reception and the request log now; the interface (also a screen surface) after launch |
| Third parties | Wake word, transcription, speaker matching, speech, microphones, speakers, screens |
| Undecided | Who writes a chat adapter and a reference adapter for a voice system |

### Open questions

- Whether any existing voice system can supply an identity assertion. On the pages read, Home Assistant's does not. If none can, a spoken channel yields `none`, or someone builds the matching. A standard nothing conforms to is not yet a standard.
- What a spoken acknowledgement should say when a request is held for confirmation and the person has walked away. The consideration recommends one sentence saying it has not started and why, the item listed under what is waiting on that member, a reminder on a verified channel after a time the group sets, and never placing it by guess.
- Minors and visitors in a room with a microphone.

### Trials not yet run

Parked here by the maintainer on 2026-12-03; transcription with a local model and the operating system's speech command are permitted if one of these proves to help today's foundation. Runners use the most capable general model by default.

**Spoken round trip.** Hypothesis: a request for information answers within two seconds and a new request is acknowledged within five, through a third party's conversation agent. Procedure: a stub conversation agent in a voice system hands text to a local script standing in for reception; time from the end of speech to the start of the reply for "what is waiting on me" and for a new request; note any time limit the voice system puts on the agent. Result: median and maximum seconds per case; any limit found.

**Speaker matching at home.** Hypothesis: an open speaker model in room conditions cannot be trusted above `claimed`. Procedure: with consent, enrol three or four voices; test at one and four metres with background noise; replay a recording of an enrolled voice through a speaker; try a cloned voice from an open model; record whether any existing voice system exposes the match to its conversation agent. All local; delete the recordings after. Result: false accepts and false rejects per condition; replay accepted or not; clone accepted or not; systems that expose an identity.

**Mishearing.** Hypothesis: transcription changes the meaning of some request-like sentences and some candidate names. Procedure: 50 spoken requests and 10 candidate steward names through a local transcription model at two distances. Result: sentences whose meaning changed, of 50; names misrecognized or triggered by ordinary speech. Not being run for now; the name record has a pronunciation and alias field in its place.

## Intended Shape

- A standards package for channel adapters: the inbound message, the presentation, the assurance list, a small set of requests for information an outside system can match itself, the privacy rules and a conformance list.
- A chat adapter as the second channel after the harness session, since it needs no hardware.
- A voice adapter only after one system is shown to meet the standard.
- The least-assurance defaults confirmed after the trials.
