---
pattern_uuid: 8665851f-afe0-409f-ad33-3269dae1fcba
pattern_slug: steward-threads-commands
title: "The steward-threads Commands"
record_schema_version: 2
scope: repository
standing: draft
pattern_type: interface
related_paths: [src/steward_convergence_engine/threads/cli.py, src/steward_convergence_engine/threads/operations.py, src/steward_convergence_engine/threads/compaction.py, .engine-stop-guard.yaml, .claude/settings.json]
governed_by:
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# The steward-threads Commands

## Applies To

The command a steward session calls to keep its threads: `steward-threads` (`task threads -- …`), which this engine implements. It writes and commits the thread events of the request log (`pattern:request-log-event`), lists and counts a session's threads, and answers the compaction hooks. The rules it applies: `guideline:threads`.

## Shape

### Global Flags

| Flag | Holds |
| --- | --- |
| `--session-uuid` | The steward session writing, as `pattern:steward-route-commands` § Global Flags gives it. Required by `note`, `record`, `merged` and `close` |

### Commands

| Command | Arguments | Does | Prints |
| --- | --- | --- | --- |
| `note` | `--request`, `--line` (one line), `--context` (where it came up) | Writes and commits `thread-noted`, minting the thread's version 7 UUID | the thread's identifier |
| `record` | `--request` (where it was noted), `--thread`, `--as` (`registry:thread-destinations`), `--identifier` (a backlog item's slug, a request's UUID or an ask's identifier), `--repository` (a slug; only, and always, for a `backlog-item`) | Refused unless the thread is `noted`. Writes and commits `thread-recorded` | the thread and the event's `event_uuid` |
| `merged` | `--request`, `--thread`, `--merged-in` (the pull request or commit) | Refused unless the thread is `recorded`. Writes and commits `thread-merged` | the thread and the event's `event_uuid` |
| `close` | `--request`, `--thread`, `--reason` | Refused unless the thread is `noted` or `recorded`. Writes and commits `thread-closed` | the thread and the event's `event_uuid` |
| `list` | `--request`, optionally | Reads, changing nothing. Without `--request`, this harness session's threads; with it, every thread of that request, whichever session noted it | the open-threads line, then each open thread: its state, line, identifiers and context |
| `count` | none | Reads this harness session's threads | the open-threads line, `Open threads: N` |
| `manual-compaction` | `--set` (`refuse`, `save-then-compact` or `compact-without-saving`), `--member-uuid` (by default the one member of the session's requests) | Writes the member's own `other.manual_compaction` in the group's configuration in the steward's worktree for the session's latest request, on its side branch, and commits it; applies the choice to this session at once. Refused without a harness session, a request, or a member | the member and the choice |
| `hook claude-code-pre-compact` | the hook's input on stdin | Claude Code's PreCompact hook (`guideline:threads` § Before Compaction); reads `other.manual_compaction` for the session's member, or the choice made in this session | for `refuse`, a `decision: block` whose reason asks the member to choose: save open items, then compact; compact without saving; or turn the refusal off for themselves, with the command that does it; for `save-then-compact`, a `decision: block` to save open items first; otherwise the instructions for the summary, or nothing |
| `hook claude-code-session-start` | the hook's input on stdin | Claude Code's SessionStart hook, matcher `compact` | `hookSpecificOutput.additionalContext` naming the steward sessions and open threads, or nothing |
| `hook opencode-compaction` | `{"session_id": …}` on stdin, the OpenCode session | The steward's OpenCode plugin, `.opencode/plugins/steward-threads.js`, from OpenCode's `compaction` session hook (`guideline:threads` § Before Compaction) | the summary instructions, as plain text, which the plugin adds to the compaction request as a system part; or nothing |
| `hook opencode-context` | `{"session_id": …}` on stdin, the OpenCode session | The steward's OpenCode plugin, from OpenCode's `context` session hook, on every model request | the session's steward state, its steward session UUIDs and open threads, as plain text, which the plugin adds to the request as a system part; or nothing |

`note`, `record`, `merged` and `close` also bind the harness session to the steward session and the request log, in `.steward-threads/sessions/` of the steward's checkout (`guideline:threads` § The Stop Guard); `list` without `--request` and `count` read that binding, in the checkout and its worktrees. The harness session is `$CLAUDE_CODE_SESSION_ID`, or else `$OPENCODE_SESSION_ID`, the variables each harness sets for its shell commands. Claude Code sets `CLAUDE_CODE_SESSION_ID` "automatically to the current session ID in Bash and PowerShell tool subprocesses" (Environment variables § Variables, Anthropic, https://code.claude.com/docs/en/env-vars, read 2026-12-15). OpenCode's shell tool sets `OPENCODE_SESSION_ID` to the session's ID for each command (OpenCode source, `packages/core/src/tool/plugin/shell.ts`, tag `v2.4.4`, https://github.com/anomalyco/opencode/blob/v2.4.4/packages/core/src/tool/plugin/shell.ts). The hooks' input and output are Claude Code's (Hooks reference, Anthropic, https://code.claude.com/docs/en/hooks § PreCompact and § SessionStart, read 2026-12-15). The stop guard's condition, `noted-threads`, is `steward_convergence_engine.threads.guard:noted_threads`, declared in `.engine-stop-guard.yaml`.

### Exit Codes

| Code | Means |
| --- | --- |
| 0 | Done |
| 1 | A hook failed; the failure is shown to the person and is never read as a block |
| 2 | Refused: an argument, a thread that cannot take the move asked, a request never opened, an event that cannot be committed, or `count` and `list` without `--request` where no harness session is set. The message says which |

## Example

```console
$ task threads -- --session-uuid 6b1e0f4c-2d8a-4f53-9c71-e3a85d20b4f6 note --request 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31 \
    --line "Group new asks by the work they touch" --context "the member's third message, while routing the booking ask"
noted thread 01938a6f-0a11-7c3e-9d2b-3f4e5a6b7c8d in request 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31
$ task threads -- count
Open threads: 1
$ task threads -- --session-uuid 6b1e0f4c-2d8a-4f53-9c71-e3a85d20b4f6 record --request 01938a6e-5c2f-7b1d-9e44-2f6a1c0b7d31 \
    --thread 01938a6f-0a11-7c3e-9d2b-3f4e5a6b7c8d --as backlog-item --identifier grouping-by-the-work --repository steward-convergence-engine
recorded thread 01938a6f-0a11-7c3e-9d2b-3f4e5a6b7c8d (01938a6f-2b40-7e1a-8c3d-4e5f6a7b8c9d)
```
