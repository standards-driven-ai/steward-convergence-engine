---
guideline_uuid: 76334630-c92a-4d2f-ba66-1330cb318b6c
guideline_slug: threads
title: "Threads: No Ask or Side Idea Is Lost"
record_schema_version: 2
standing: draft
governed_by:
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# Threads: No Ask or Side Idea Is Lost

How a steward session keeps every ask and side idea that comes up while it pushes the original goal through, from the moment it is raised until something durable holds it. Read it before acting as the steward, and before changing the threads ledger, its guard or its hooks. Why: `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`. The commands: `pattern:steward-threads-commands`.

## Noting a Thread

- A **thread** is one ask or side idea that comes up in a steward session, whoever raises it: the member, the steward itself, or an engine's report. The original goal of the request is not a thread; every other ask or idea is.
- The steward notes it **as soon as it comes up**, before answering anything else in the same reply: `task threads -- --session-uuid … note --request … --line … --context …`.
  - `--request` is the request whose conversation it came up in. A thread that comes up while no request is open opens one first (`guideline:reception-and-the-request-log` § Reception).
  - `--line` is the thread in one line, in the words of whoever raised it where they fit.
  - `--context` points to where it came up (which message, pull request, or file named by its repository and repository-relative path, never a path on this machine), so that a later reader can find what surrounded it.
- Noting is cheap and never waits on a judgement. A thread the steward is unsure about is noted, then closed if it goes nowhere; it is never left unnoted.
- The ledger is the request log: each thread and each move it makes is an event in the request where it was noted (`registry:request-log-event-kinds`, the fields: `pattern:request-log-event`), committed as it is written, so it outlives the session and any compaction.

## Recording a Thread

- A thread is **recorded** once something durable holds it with enough context for another session to resume it without this conversation, and `task threads -- … record` names that holder (`registry:thread-destinations`):

| The thread is | Recorded as | With |
| --- | --- | --- |
| Work to do now, in this request | `ask` | The ask routed for it (`guideline:routing` § Asks) |
| Work to do now, apart from this request | `request` | The request opened for it |
| Work to do later, or an idea not yet ready | `backlog-item` | A backlog item in the repository that owns it, with its defined target, trigger and known gap (`task record -- new backlog`) |

- "Enough context to resume" is the bar of a backlog item's Context to Resume: where it came from, the options already weighed, the constraints, and the open questions. A line and a pointer to a conversation that will be compacted is not enough.
- A thread is **merged** (`task threads -- … merged`) when the work that holds it reaches its repository's default branch: the steward session that organizes that merge marks it, and any later session that finds it merged with `task threads -- list --request …` does. It is **closed** (`task threads -- … close --reason …`) when it goes no further: a duplicate, withdrawn, or overtaken. A thread's later moves go in the request where it was noted. Once that request's log has merged, the next move starts the log's side branch again from the default branch, and the steward opens a new request-log pull request for it (`guideline:reception-and-the-request-log` § The Request Log). A thread moves only forward: noted, then recorded or closed; recorded, then merged or closed (`registry:thread-states`).

## The Stop Guard

- A steward session may not end while a thread it noted is still only `noted`. The kernel's stop guard asks the steward's condition, `noted-threads` (`.engine-stop-guard.yaml`; the kernel's `guideline:stop-guard` § Conditions), and blocks the stop naming each such thread with the commands that record or close it.
- The guard follows the kernel's bounds: it never traps a session (the kernel's `guideline:stop-guard` § Limits). Running short of context or budget is never a reason to close a thread; closing one needs a reason of its own.
- The guard knows a session's threads through its **binding**: each `task threads` command, run in the harness's shell, binds the harness's session identifier to the steward session and the request logs it used, on this machine only (`.steward-threads/`, ignored by git), since the request log never holds a harness's identifier (`guideline:reception-and-the-request-log` § The Request Log). A command run outside a harness warns that the guard cannot hold the session to its threads.
- A subagent is not held to its session's threads, as the kernel holds it only to work it started (the kernel's `guideline:stop-guard` § Subagents).
- A thread left noted by a session that ended anyway (released past the bounds, or on another machine) stays in its request's log. A later steward session lists a request's open threads with `task threads -- list --request …` and records or closes them.

## Before Compaction

- **Claude Code.** A PreCompact hook acts before a **manual** compaction as the member's `other.manual_compaction` says (`registry:steward-configuration-options`). `refuse`, the default, refuses it once and asks the member to choose: save open items as threads (note each ask or idea not yet noted, and record or close each thread only noted), then compact; compact without saving, by compacting again, which goes ahead; or turn the refusal off for themselves. `save-then-compact` refuses it once, and the session saves open items as threads and compacts again, without asking. `compact-without-saving` lets it go ahead at once. The offer is made before each manual compaction, threads only noted or not. Turning the refusal off is offered in the session, never by pointing the member at a file: with the member's answer, the session runs `task threads -- manual-compaction --set …`, which applies the choice to the session at once and writes it as the member's own setting in the group's configuration, on the request's side branch, so it holds for the member's later sessions once the request's group-workspace pull request merges. A group, or a member for themselves, sets the value; the member's own wins. The session's member is the one member taking part in the requests it used; when there is not exactly one, the group's value applies, and the command needs `--member-uuid`. It never refuses an automatic compaction, which can be the one Claude Code runs to recover at the context limit (Hooks reference, Anthropic, https://code.claude.com/docs/en/hooks § PreCompact and § SessionStart, read 2026-12-15). Whenever a compaction goes ahead, it tells the summary to keep every ask or idea not yet noted, the steward session UUIDs, and each open thread. After compaction, a SessionStart hook with the `compact` matcher gives the session back its steward session UUIDs and open threads. Both hooks are committed in `.claude/settings.json` beside the kernel's, which keeps them (the kernel's `guideline:stop-guard` § Installing).
- **OpenCode.** The steward's plugin, `.opencode/plugins/steward-threads.js`, does two things through OpenCode's session hooks (OpenCode source, `packages/plugin/src/promise/session.ts`, `SessionHooks`, tag `v2.4.4`, https://github.com/anomalyco/opencode/blob/v2.4.4/packages/plugin/src/promise/session.ts). On each compaction, manual or automatic, its `compaction` hook adds the summary instructions as a system part of the summary request; that hook cannot refuse a compaction, so OpenCode is never refused. On every model request of a session bound to a steward session, its `context` hook adds the session's steward state, its steward session UUIDs and open threads, as a system part, so the session keeps them across a compaction whatever the summary kept. The stop guard holds the session as in Claude Code.

## The Open-Threads Count

- Every steward reply to a member ends with the line `task threads -- count` prints (`pattern:steward-threads-commands` § Commands): the number of open threads, where open means noted or recorded and not yet merged or closed. It is part of the reply's presentation (`guideline:channels-identity-and-presentation` § Presenting Messages to Members). Today the only channel is text in the terminal; other forms come with the member's interface (`backlog:member-interface-for-efforts-and-messages`).
