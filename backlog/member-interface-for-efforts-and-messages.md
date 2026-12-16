---
backlog_item_uuid: 716dfe60-b449-4182-a1e5-f425aa0e31de
backlog_item_slug: member-interface-for-efforts-and-messages
title: "A member interface: a view over all efforts, and messages as cards"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-11-23
discovered_by: "A steward engine session, 2026-11-23"
trigger: "After launch, once the software engines can build it"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 50204067-96bd-4fa0-a750-81c859cae914, record_title: "The steward tracks efforts against the group's goals and carries what a person starts to completion"}
---

# A member interface: a view over all efforts, and messages as cards

## What

An interface for members over the steward's work:

- **A view of all efforts** with light visual status: in flight, emerging challenges, bug rates, progress toward goals such as audience growth. Clicking an effort opens its dashboard: the bodies of work in flight, how each was routed, which engines are involved, what is running, the smaller tasks within, and the change records.
- **Questions coming back from engines** answered there.
- **Messages as discrete cards**, each answerable and checkable on its own. Checked cards are hidden behind a filter or tab. A stream of cards, not one continuous scroll.

- **Not tied to a terminal session.** One place for a member to talk with the steward and follow many concurrent Changes, without hopping between terminal sessions, with unread messages and open questions surfaced. It may be a graphical interface or another form, depending on how it is used.

It need not be purely graphical.

## Why It Matters

A member sees every open effort at once and can answer one item to unblock work while reviewing the rest.

## Context to Resume

- The maintainer, 2026-11-23T23:52:36Z: "having a view where maybe you open up and you see what all these efforts are, and maybe we have some light visual status"; "it doesn't have to like purely be a GUI." The software engines come online first and build it.
- 2026-11-27T08:14:30Z, on cards: messages "that could be responded to one by one and checked off", as individual cards rather than a continuous scroll.
- 2026-12-03T21:09:40Z (D15): no interface is built before launch; the maintainer runs the steward through the harness until after launch. The foundation is built now so the interface needs no foundation change.
- Efforts: `decision:2026-11-23-the-steward-tracks-efforts-against-goals`.
- 2026-12-15, steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`: a way to talk with the steward not tied to one terminal session. Today each engine session runs in its own terminal (`guideline:engine-sessions`) and the member speaks to a steward session in the harness; with many Changes in flight the member visits each session to learn what is waiting, and a question asked in a session the member is not looking at waits unseen. The maintainer then folded this into this item, as "a GUI, or another form, depending on how it's used" (answer on steward pull request #3).
  - **Defined target for that slice:** one conversation surface per member, fed by the request log and the message queue (`guideline:messages-between-steward-and-engines`), that lists every request and Change with its state, shows each unread message or open question with its stable identifier (`backlog:stable-question-ids-across-turns`), and takes the member's answer back to the session that asked, without the member attaching to it. It needs a read/unread state per member and message, and a listing of what waits on each member across requests.
  - **Known gap meanwhile:** the member follows Changes by attaching to sessions (`task route -- sessions`); nothing marks a message read or unread.
  - **Open:** what "read" means for a message a session acted on but the member never saw.
  - **Related:** `backlog:spoken-and-multi-channel-steward-interaction`, `backlog:associating-inbound-messages-with-requests`, `backlog:open-questions-in-one-place`.
