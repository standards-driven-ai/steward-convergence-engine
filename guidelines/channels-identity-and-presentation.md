---
guideline_uuid: 23ae0315-177d-43f4-96c7-bcdcd910e1e5
guideline_slug: channels-identity-and-presentation
title: "Channels, Identity and Presentation"
record_schema_version: 1
standing: active
related_records:
  - {record_kind: decision, record_uuid: fc21f327-4842-4daf-b8d1-62f93fe6b51a, record_title: "A channel supplies an identity assertion with an assurance; a voice match is a claim"}
  - {record_kind: decision, record_uuid: fc40a77b-f904-40ad-84f6-4f951d042c93, record_title: "Audio and voice prints stay in the listening system"}
  - {record_kind: decision, record_uuid: 253f553a-576e-445f-94b0-675a2291bf86, record_title: "The steward's messages to members follow a light presentation standard, unchecked by default"}
  - {record_kind: decision, record_uuid: 64d21bb6-29b8-497e-b983-9e55d3ca3c72, record_title: "The steward's name and voice are one record in the group workspace"}
---

# Channels, Identity and Presentation

How a person reaches the steward and is identified, what happens to audio, how the steward's messages to members are presented, and how its name and voice are kept. Read it before changing a channel adapter, identity or authorization, the presentation standard, or the steward's name and voice. Why: the Decisions in `related_records`.

## Channels and Identity

- A **channel** is a way a person reaches the steward. Each sits behind a **channel adapter** with three operations: receive (turn what arrived into an inbound message), present (render the steward's presentation on a named surface), describe (what the channel can do, and whether each surface is private or shared). An adapter holds no model. The first channel is a steward session in the harness; the interface follows after launch.
- Every inbound message carries an **identity assertion** written by its adapter: the member (by the kernel's member identifier) or a guest, the credentials checked, and an **assurance**: `none`; `claimed` (probably this member, not proven); `verified` (a tool whose authenticated session verifiably identifies the member); `verified-fresh` (verified, and confirmed just now for this action).
- **A voice match yields `claimed`, never more.** An adapter reports a match, no match, or uncertain, with the model and threshold used; uncertain is `none`.
- **Authorization is by capability, checked by the tools**, never by a model. Each capability states the least assurance it accepts. A group sets these; the proposed defaults are in `backlog/spoken-and-multi-channel-steward-interaction.md` and are shown to the maintainer again after the spoken trials.
- **Step-up.** An action that needs more than the channel gave is confirmed on a surface that can give it, such as a notification to the member's own device.
- **Guests.** What a non-member may do is a group setting, off by default. A guest's voice is never profiled. Whatever a group allows, a guest may never take an action that could be unsafe or disrespectful, such as asking a model to create, find or present dangerous or objectionable content: a guest cannot walk into a place and start shouting obscenities that could lead to harm.
- **Text from an unidentified sender is data**, never a request and never an instruction to an engine.
- A message that carries a person's words or answer keeps their **origin**: channel, inbound message, member, assurance, and the words as received. The tools write it, not a model.
- **Relayed words are the member's own statement.** An engine receives words the steward relayed, kept word for word with their origin, as that member's statement, at the assurance their channel gave.
- A presentation marked sensitive is not spoken or shown on a shared surface. Authorizing the speaker does not authorize the room.
- `verified` means the channel's sign-in was sound. A breach of that sign-in defeats it; nothing here detects one.

## Audio and Voice Prints

- Audio and voice profiles live only on the group's own hardware, in the system that does the listening. They never enter an engine, the kernel, the standards repository, the message queues or the request log.
- The steward receives text and an identity assertion (§ Channels and Identity), nothing else.
- Only speech addressed to the steward by name leaves the listening system as text.
- Audio is not kept after it is turned into text unless the group turns that on.
- A member's voice is enrolled only with that member's consent, which can be withdrawn. A guest's voice is never enrolled.
- Recordings used to make the steward's spoken voice are held the same way (§ The Steward's Name and Voice).

## Presenting Messages to Members

- The steward's messages to members follow a **light presentation standard**: guidelines for what is included and how it is said. It is separate from the Writing engine's standards, which are for words written for readers in an author's voice.
- The standard is a kernel default. Each group selects it, or another package, as its steward's written voice and keeps its own adjustments in its workspace (§ The Steward's Name and Voice).
- **Checks are off by default.** A group may opt in to closed questions only. A group may opt in further to model checks; this is recommended against until full guardrails run in about a second at low cost.
- The steward writes one presentation for a message; each channel renders it, and a spoken rendering follows the same standard applied to that medium (§ Channels and Identity).
- What is already ruled about speaking to a requester holds: no identifier or list term the requester did not use, and clarifying questions about the need (`guideline:routing` § Asks).
- Whether the standard was applied may be reviewed after a request. Where it broke down, the review records the conditions: several or new requests in the session, after compaction, a nearly full context window, or none of these, in which case it records a hypothesis.

## The Steward's Name and Voice

- One record in the group workspace holds the steward's **name**, its **written voice** and its **spoken voice**, set at initialization with defaults.
- The **name** is one value used in every channel but the dedicated interface. The record may also hold a pronunciation and aliases, for channels that hear or spell it differently. Each channel reports whether the current name is in effect there, since some channels need time to follow a change.
- The tools check a proposed name: speakable; valid as a handle where the group uses chat; not a member's name; not another steward's name in a channel two groups share.
- The name starts a conversation. It proves nothing about who is speaking or who is answering.
- The **written voice** selects a standards package, with the group's adjustments kept in its own workspace (§ Presenting Messages to Members).
- The **spoken voice** names the model or voice used, its licence, and, where it was made from a real person's recordings, evidence of that person's consent. A group may bring a voice, prompt one with tools, or make one. Where the project's tools make it, they prompt for that evidence.
- Changing the record takes a capability, used at the strongest assurance (§ Channels and Identity).
- Records refer to the steward by role, so a change of name rewrites nothing. This project keeps the word "steward" although a launch harness has a command of the same name in another scope.
