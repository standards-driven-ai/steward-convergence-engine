---
backlog_item_uuid: a868047d-9c9f-44bb-8f55-50ce5e8c273c
backlog_item_slug: steward-name-and-voice-configuration
title: "The steward's name, written voice and spoken voice, set per group"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-03
discovered_by: "A steward engine session, 2026-12-03"
trigger: "When initialization is built, or a group first addresses its steward outside the dedicated interface"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: 64d21bb6-29b8-497e-b983-9e55d3ca3c72, record_title: "The steward's name and voice are one record in the group workspace"}
  - {record_kind: decision, record_uuid: 253f553a-576e-445f-94b0-675a2291bf86, record_title: "The steward's messages to members follow a light presentation standard, unchecked by default"}
  - {record_kind: decision, record_uuid: c0ecb34b-6868-4b31-9568-d222950789b4, record_title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces"}
  - {record_kind: decision, record_uuid: fc21f327-4842-4daf-b8d1-62f93fe6b51a, record_title: "A channel supplies an identity assertion with an assurance; a voice match is a claim"}
---

# The steward's name, written voice and spoken voice, set per group

## What

Three per-group settings the maintainer described on 2026-12-03. The rules are now draft Decisions, `decision:2026-12-03-the-stewards-name-and-voice-are-one-record` and `decision:2026-12-03-messages-to-members-follow-a-light-presentation-standard`; what remains is building them.

- **A name.** A person addresses the steward by name to start. The group picks it at initialization and may change it at any time if authorized. It is the same in every channel but the dedicated interface: the same name mentioned in chat as spoken aloud.
- **A written voice.** How the steward presents to a requester (what is included and how it is said) follows a light version of a writing standard, and each group chooses its own.
- **A spoken voice.** Configurable per group, possibly produced by an open model; a group could create its own.

## Why It Matters

`decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` lists what initialization asks and where member configuration lives, and has no place for these yet. Until the record and its tools exist, no channel can read the steward's name from one place.

## Context to Resume

From a consideration of 2026-12-03; ruled the same day.

### What is recorded

- The maintainer recorded on 2026-11-26 that the directions for how agents write to a member are not the Writing engine's voice and may become a separate voice for agent-to-human communication, a default that can grow and be replaced, with no full battery, at first no closed-question check, and an audit after a request.
- The Writing engine's stated purpose excludes agent-facing documentation, standards prose, records and chat output.
- The kernel's `guideline:repository-routing`: a minor adjustment to a selected package for one's own voice "is an override in their own workspace".

The maintainer's ruling of 2026-12-03 settles how these fit: messages to members follow a light presentation standard of their own, unchecked by default.

### Shape of the record

One record in the group workspace, beside the members and their configuration, set at initialization:

```yaml
steward_name: …
pronunciation: …                      # optional, for channels that speak or hear the name
aliases: […]                          # optional, other spellings or hearings that mean the same name
written_voice: {standards_package: …, overrides: …}
spoken_voice: {source: brought | prompted | made, model: …, licence: …, consent_evidence: …}
channels: [{channel: …, handle: …, name_in_effect: true}]
```

### Who may change it

A capability, new, to be added to the kernel's capability registry (`registry:capabilities`; the kernel's `guideline:members-and-grants`), used at the strongest assurance (`decision:2026-12-03-a-channel-supplies-an-identity-assertion`).

### The name

- One value, with each channel reporting whether it is in effect. In a spoken setup a new name is a wake word model to train: Home Assistant says "anyone can train a basic model of their own wake word" and that one of its engines "only works for English wake words" (home-assistant.io/voice_control/about_wake_word, read 2026-12-03). So "any time" holds for the record at once and for each channel when its adapter can follow.
- Checks on a proposed name: speakable; valid as a handle where the group uses chat; not a member's name; not another steward's name in a channel two groups share; not a common word that triggers by accident.
- The name starts a conversation. It proves nothing about who is speaking or who is answering.
- Records refer to the steward by role, so a change of name rewrites nothing.

### The spoken voice

- Piper is "A fast and local neural text-to-speech engine", GPL-3.0, with voice licences documented separately and a guide to training new voices, neither read (github.com/OHF-Voice/piper1-gpl, read 2026-12-03).
- A group may bring a voice, prompt one with tools, or make one; where the project's tools make it they prompt for evidence of consent (ruled 2026-12-03).
- Open software can clone a voice from a sample recording (github.com/coqui-ai/TTS, read 2026-12-03; the licence of its model weights is not stated on the page read).
- A voice made from a real person's recordings needs that person's recorded consent, which can be withdrawn, and a check of the model's and the voice's licence.
- Recordings used to make a voice are personal data and stay in the group's own workspace or hardware, never in an engine, the kernel or the standards repository.

### The written voice and presentation

`decision:2026-12-03-messages-to-members-follow-a-light-presentation-standard`. Where the standard itself lives (the maintainer suggested a kernel default on 2026-11-26) is for the kernel to rule.

## Intended Shape

- The name and voice record added to what initialization sets, with defaults, and to the option tiers of the bringing-online Decision.
- A tool check for proposed names.
- A capability for changing the record, raised with the kernel.
- The light presentation standard written, with its opt-in checks.
