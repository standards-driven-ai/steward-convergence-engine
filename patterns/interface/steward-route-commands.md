---
pattern_uuid: 58dfa313-3e40-4e9b-b912-82c62f92f1da
pattern_slug: steward-route-commands
title: "The steward-route Commands"
record_schema_version: 1
scope: repository
standing: active
pattern_type: interface
related_paths: [src/steward_convergence_engine/routing/cli.py, src/steward_convergence_engine/routing/operations.py]
related_records:
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
  - {record_kind: decision, record_uuid: 1177b893-7db3-4111-9c33-3286dfe6448a, record_title: "Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless"}
---

# The steward-route Commands

## Applies To

The command a steward session calls to route: `steward-route` (`task route -- …`), which this engine implements. It lists what a routing decision needs, writes and commits the request-log events that record it (`pattern:request-log-event`), and starts, lists and stops the engines' sessions. The rules it applies: `guideline:routing` § The Routing Tool; the order a session calls it in: `pattern:acting-as-the-steward`.

## Shape

### Global Flags

| Flag | Holds |
| --- | --- |
| `--cache` | The engine catalog cache; default, the kernel's (`engine-catalog`) |
| `--session-uuid` | The steward session writing: the version 4 UUID `open` printed. Required by `record`, `correct`, `start` and `stop`; `open` mints one when it is not given. A harness's own session ID is never given here |

### Commands

| Command | Arguments | Does | Prints |
| --- | --- | --- | --- |
| `workspace set-group` | the group workspace's checkout, or its `workspace_uuid` when the machine's workspace directory lists it | Lists a checkout in the machine's workspace directory when it is not there; names the workspace in the steward's machine setting (`steward.yaml`, beside that directory). Refuses a workspace that is, or holds, the steward's own repository | what it listed and named, then as `workspace show` |
| `workspace show` | none | Reads the machine setting | the workspace's UUID, the setting that named it, its checkout and its request log |
| `catalog` | none | Reads the catalog | each engine's slug, the result kinds it produces, its repository and commit |
| `open` | `--summary` (one line), `--participant` (a `member_uuid`; repeated), `--conversation` | Writes and commits `request-opened` | the request's identifier, and the session's UUID to pass to later commands |
| `record` | `--request`, `--ask` (when routed before), `--asked`, `--restated`, `--result-kind`, `--engine` (left out when no engine produces the kind), `--reason`; optionally `--confirmed-by` with `--confirmation`, and `--second-kind` with `--second-classifier`, each pair together | Writes and commits `routing-decision`; when no catalogued engine produces the kind, writes and commits `unproduced-kind` instead and exits 3 | the ask, the kind, the engine, the engines producing the kind and the decision's `event_uuid`, with the reminder to report the route |
| `correct` | `--request`, `--decision` (the `event_uuid` corrected), `--result-kind`, `--engine`, `--reason`, `--corrected-by` (a `member_uuid`) | Writes and commits `routing-correction` | the correction's `event_uuid` |
| `start` | `--request`, `--engine` (a catalogued engine with a local checkout), `--harness` (`claude-code`, the default, or `opencode`) | Starts the engine's session detached in tmux, in its checkout, with the request's queue in its environment (`steward-messages environment`), in auto mode; then writes and commits `run-started` | the run's `event_uuid` and the command that attaches to the session |
| `sessions` | `--request` | Asks the session host which of the request's engine sessions it is running | each engine, its session's name, whether a person is attached, and the command that attaches to it |
| `stop` | `--request`, `--engine` (one with a run for the request), `--reason` | Stops the engine's session; then writes and commits `run-stopped` | the event's `event_uuid` |

`workspace set-group` and `workspace show` stand until the kernel names the group workspace in its own machine setting; they then pass through to the kernel's command.

### Exit Codes

| Code | Means |
| --- | --- |
| 0 | Done |
| 2 | Refused: an argument, the request log, an event that cannot be committed, a command the session host refused, or a group workspace that is not named or not found. The message says which |
| 3 | No catalogued engine produces the result kind: the ask was recorded as `unproduced-kind` and goes to the member |

## Example

```console
$ task route -- open --summary "Online table booking" --participant 4f1c2a9e-0000-4000-8000-000000000001 --conversation "the harness session"
opened request 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31 in /path/to/group-workspace/request-log
session 6b1e0f4c-2d8a-4f53-9c71-e3a85d20b4f6: pass --session-uuid 6b1e0f4c-2d8a-4f53-9c71-e3a85d20b4f6 to later commands
$ task route -- --session-uuid 6b1e0f4c-2d8a-4f53-9c71-e3a85d20b4f6 start --request 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31 --engine software-product
started software-product for request 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31 (run 01938a6e-7a10-7c4e-a2b8-5d3f9e0c1b64); attach: tmux attach -t software-product-2f6a1c0b7d31
```
