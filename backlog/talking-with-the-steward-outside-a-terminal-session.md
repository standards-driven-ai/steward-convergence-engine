---
backlog_item_uuid: dc36f461-dbac-42c6-b8b6-32dc6457b72b
backlog_item_slug: talking-with-the-steward-outside-a-terminal-session
title: "Talking with the steward outside a terminal session, with unread messages surfaced"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "When a member runs more Changes at once than the open terminal sessions can be followed, or the member interface is designed"
concerns: [session-conduct]
related_records:
  - {record_kind: backlog_item, record_uuid: 716dfe60-b449-4182-a1e5-f425aa0e31de, record_title: "A member interface: a view over all efforts, and messages as cards"}
---

# Talking with the steward outside a terminal session, with unread messages surfaced

## What

A way for a member to talk with the steward that is not tied to one terminal session: one place to follow many concurrent Changes, without hopping between twenty tabs, with unread messages surfaced.

## Why It Matters

Today each engine session runs in its own terminal (`guideline:engine-sessions`), and the member speaks to a steward session in the harness. With many Changes in flight, the member must visit each session to learn what is waiting, and a question asked in a session the member is not looking at waits unseen.

## Context to Resume

- Where it came from: the maintainer's steward request of 2026-12-15 (request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).
- **Defined target:** one conversation surface per member, fed by the request log and the message queue (`guideline:messages-between-steward-and-engines`), that lists every request and Change with its state, shows each unread message or open question (with its stable identifier: `backlog:stable-question-ids-across-turns`), and takes the member's answer back to the session that asked, without the member attaching to that session.
- **Known gap meanwhile:** the member follows Changes by attaching to sessions (`task route -- sessions`); nothing marks a message read or unread.
- **Related:** `backlog:member-interface-for-efforts-and-messages` (the view over efforts and messages as cards; no interface is built before launch), `backlog:spoken-and-multi-channel-steward-interaction`, and `backlog:associating-inbound-messages-with-requests` (placing a message that arrives outside a request).
- **Open:** whether this is the member interface's first slice or a separate channel (a chat client, a notification feed); what "read" means for a message a session acted on but the member never saw.

## Intended Shape

A read/unread state per member and message in the record, a listing of what waits on each member across requests, and one channel that answers into the queue; then the member interface builds on it.
