---
backlog_item_uuid: 7a6fc026-60e3-40bc-ab21-e46d635dec96
backlog_item_slug: the-steward-starts-engine-sessions-itself
title: "The steward starts, lists and stops engine sessions in the session host itself"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session building steward-route, 2026-12-09"
trigger: "When a member has to paste a start-hint command by hand more than occasionally"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 05c2460e-4199-4a6b-a5e1-b1355438fe2c, record_title: "The steward and an engine exchange messages through a message queue; neither reads the other's transcript"}
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
---

# The steward starts, lists and stops engine sessions in the session host itself

## What

`steward-route start-hint` prints the tmux command that starts an engine's session; nothing runs it. `guideline:engine-sessions` § Running a Session gives the session host four operations: start, list with state, give the command to attach, and stop. Only the attach command exists, and only as printed text.

## Why It Matters

While the steward cannot start sessions itself, a person pastes the printed command. That is a small form of the carrying that `decision:2026-12-09-the-steward-routes-automatically-and-reports-each-route` rules out. The host also does not record the exact command and flags each run started with, which resuming a session needs.

## Context to Resume

- `steward_convergence_engine.routing.operations.start_hint` builds the command, including the environment from `steward-messages environment`.
- The harness commands are listed in `HARNESS_COMMANDS`.

## Intended Shape

**Target:** a session-host module with start, list, attach and stop over tmux, in which start records the command and flags as an event. A test drives it against a stub host. **Gap until then:** the steward session runs the printed command, and the member attaches with the printed attach command.
