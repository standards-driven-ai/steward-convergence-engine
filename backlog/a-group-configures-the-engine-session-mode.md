---
backlog_item_uuid: cc59d704-0204-4801-893d-c530b32c3ad2
backlog_item_slug: a-group-configures-the-engine-session-mode
title: "A group configures the mode engine sessions start in"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-09
discovered_by: "A steward engine session acting on review findings, 2026-12-09"
trigger: "When a group asks for engine sessions to start in a mode other than auto"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 1177b893-7db3-4111-9c33-3286dfe6448a, record_title: "Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless"}
---

# A group configures the mode engine sessions start in

## What

`steward-route start` always starts an engine session in the harness's auto mode (`routing.engine_sessions.HARNESS_COMMANDS`). `guideline:engine-sessions` § Running a Session says a group may configure another mode, and `decision:2026-12-03-engine-sessions-run-interactively-in-auto-mode` says the same. But no option in `registry:steward-configuration-options` lets a group choose.

## Why It Matters

A group that wants sessions to ask before acting, such as one working in a regulated area, cannot get that from the steward. It would have to start each session by hand, which brings back the carrying that routing removes.

## Context to Resume

- Found by the review of the fixes on 2026-12-09.
- Each harness names its modes differently: Claude Code uses `--permission-mode`, and OpenCode has its own settings. So the option needs a harness-neutral value that is mapped to each harness.
- The run's `run-started` event already records the exact `harness_command`. A configured mode would show up there with no new field.

## Intended Shape

**Target:** an option `engines.steward.engine_session_mode`, in a tier below the first, with the default `auto`. `start` reads it through `configuration.preferences` and maps it to each harness's flags, and there is a test for each mode. **Trigger:** when a group asks for engine sessions to start in a mode other than auto. **Gap meanwhile:** every session starts in auto mode.
