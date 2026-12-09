---
backlog_item_uuid: 7f64ea68-482a-4617-b50e-61afc699a33b
backlog_item_slug: routing-events-committed-as-they-occur
title: "steward-route commits the events it writes to the request log"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session building steward-route, 2026-12-09"
trigger: "Before the request log is shared across hosts, or a second steward session writes to it"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
---

# steward-route commits the events it writes to the request log

## What

`steward-route` writes request-opened, routing-decision and routing-correction events into the group workspace's request log, and `steward-messages` writes holder events and acknowledgements, but neither commits what it writes. `guideline:reception-and-the-request-log` § The Request Log says the steward's program commits events as they occur.

## Why It Matters

Until they are committed, the events exist only in one checkout's working tree. A second host or a later session reading the default branch does not see them, and uncommitted events can be lost with the checkout. Committing them is also what lets the log be shared across hosts as `decision:2026-12-03-the-request-log-is-a-record-of-events` intends.

## Context to Resume

- What writes events: `steward_convergence_engine.routing.request_log.add_event` and `messages.holders.take_hold`, plus the kernel's queue through `messages.steward_mail`.
- Open questions: whether to commit each event on its own or in batches per command; which branch the events go on; and how a commit that fails is reported, given that an event must never be silently lost.

## Intended Shape

**Target:** each command that writes events commits them in the group workspace, with a message naming the request and the event kinds, and reports any commit that fails loudly. **Gap until then:** events stay uncommitted in the working tree, and the steward session commits them by hand.
