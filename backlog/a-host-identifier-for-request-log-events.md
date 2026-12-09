---
backlog_item_uuid: e52d4938-afd9-4397-8db3-39191c6be829
backlog_item_slug: a-host-identifier-for-request-log-events
title: "A host identifier on every request-log event"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session building steward-route, 2026-12-09"
trigger: "The kernel pin moves to a commit whose machine setting carries a host_uuid (the kernel branch kernel/machine-group-and-bounds is building one), or before a second host writes to a group's request log, whichever comes first"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
---

# A host identifier on every request-log event

## What

`guideline:reception-and-the-request-log` § The Request Log says every event names the host and session that wrote it by identifier, and that what is true of one machine is kept beside the record, keyed by a host identifier. Events written now carry a `session_uuid`, but no host identifier exists to carry.

## Why It Matters

Once a second host writes to the same log, nobody can tell which machine wrote an event, and host-local state cannot be kept apart from the record.

## Context to Resume

- The identifier must not be a machine name, which can be personal.
- The maintainer ruled that the kernel owns it: a `host_uuid` in the kernel's machine setting that names the group workspace, being built on the kernel branch `kernel/machine-group-and-bounds`.
- Events are written through `routing.operations.write_event`, holder events through `messages.holders.take_hold`; both are where `host_uuid` is added.

## Intended Shape

**Target:** once the pin includes it, every event carries the kernel machine setting's `host_uuid`, read through the kernel's reader, and `pattern:request-log-event` lists it among the fields every event carries; this item is then deleted. **Gap until then:** events name only the session.
