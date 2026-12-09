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
trigger: "Before a second host writes to a group's request log"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
---

# A host identifier on every request-log event

## What

`guideline:reception-and-the-request-log` § The Request Log says every event names the host and session that wrote it by identifier, and that what is true of one machine is kept beside the record, keyed by a host identifier. Events written now carry a `session_id`, but no host identifier exists to carry.

## Why It Matters

Once a second host writes to the same log, nobody can tell which machine wrote an event, and host-local state cannot be kept apart from the record.

## Context to Resume

- Events are written by `routing.request_log.add_event` and `messages.holders.take_hold`.
- The identifier must not be a machine name, which can be personal. A UUID minted once per machine and kept in the steward's machine setting (`steward.yaml`, beside the machine workspace directory) is the obvious candidate.

## Intended Shape

**Target:** a `host_uuid` minted by the tools on first use, stored in the steward's machine setting, and written on every event. **Gap until then:** events name only the session.
