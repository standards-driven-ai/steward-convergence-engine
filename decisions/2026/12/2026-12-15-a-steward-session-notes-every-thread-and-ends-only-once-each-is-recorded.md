---
decision_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465
decision_slug: 2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded
title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"
record_schema_version: 1
scope: repository
decided_on: 2026-12-15
concerns: [session-conduct, guardrails]
extends:
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
related_records:
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
related_paths: [guidelines/threads.md, .engine-stop-guard.yaml, .claude/settings.json, src/steward_convergence_engine/threads/]
---

# A steward session notes every ask and side idea as a thread, and ends only once each is recorded

## Challenge Statement

While a steward session pushes a request's original goal through, many side ideas and further asks come up: from the member, from the steward's own reading, from engines' reports. Some are set down to be dealt with later and are then lost: the session ends, or its conversation is compacted into a summary that drops them, before anything durable records them. The maintainer raised this as a need in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`. Nothing in the steward records an ask until it is routed, so an idea that is never routed leaves no trace. The kernel's stop guard (`decision:2026-12-02-a-stop-guard-blocks-a-session-that-still-owes-work`, ratified) already blocks a session that owes work, and lets an engine declare conditions of its own in `.engine-stop-guard.yaml`, but no condition knows of an idea that was raised and not recorded.

## Decision

- **Every ask or side idea is a thread**, noted as soon as it comes up, in one line with a pointer to its context: `task threads -- note`.
- **The ledger is the request log.** Each thread and each move is an event in the request where it came up: `thread-noted`, `thread-recorded`, `thread-merged`, `thread-closed`. A thread is `noted`, then `recorded` (a backlog item, a request or an ask holds it with enough context to resume it) or `closed`; a recorded thread is then `merged` or `closed`. The steward session that organizes the merge of the work holding a thread marks it `merged`, or any later session that finds it merged; every move is written in the request where the thread was noted. A move written once that request's log has merged starts the log's side branch again from the default branch, so it goes in a new request-log pull request: the maintainer's answer to ST-Q3 in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, "when a thread moves after its request's log has merged, always open a new request-log PR".
- **A steward session does not end while a thread it noted is only `noted`.** The steward declares a stop-guard condition, `noted-threads`, in `.engine-stop-guard.yaml`; the kernel's guard asks it and keeps its bounds. No change to the kernel is needed.
- **A harness session is bound to its steward sessions on its machine only**, so the guard, which is given the harness's session identifier, can find the threads, while the request log keeps naming sessions by `session_uuid` alone.
- **Before compaction**, in Claude Code, a manual compaction is refused once, offering two options: save open items as threads, then compact; or compact without saving, by compacting again. Refusing is an option of the group's configuration, on by default, which the group may turn off (`other.manual_compaction_offers_saving_threads`, `registry:steward-configuration-options`): the maintainer's answer to ST-Q6, "compaction refusal is configurable. The default refuses, offering two options: compact after saving open items as threads, or compact without saving." The refusal itself says it can be turned off, naming the setting, its file and its values, as the maintainer asked: "It should be clear that the manual compaction refusal may be turned off when it happens." An automatic compaction is never refused. Whenever a compaction goes ahead, the summary is told to keep every unnoted idea, the steward session UUIDs and the open threads, and after compaction the session is given them back.
- **Every steward reply ends with the open-threads count**, the number of open threads: the maintainer's answer to ST-Q4, "the count is the number of open threads". Today the only channel is text in the terminal; other forms come with the member's interface.

The rules and commands: `guideline:threads`, `pattern:steward-threads-commands`.

## Rationale

The aim is that nothing raised is lost, at a cost low enough that noting never waits on a judgement. Noting is one command with one line and a pointer; the judgement of what holds the idea, and with what context, can come later in the session, and the guard makes sure it does come before the session ends. The two steps match the two risks: an idea not written anywhere, which noting removes at once, and an idea written as a line no later session could act on, which recording removes before the conversation that explains it is gone.

The request log is the right home because it already is the steward's durable record: committed as written, shared across hosts, read by every later session, and organized by request, which is where a thread's context lives. A ledger beside it would be a second store to keep in agreement with it, with its own commit and sharing rules. Since every inbound message is placed in a request before any session works on it (`decision:2026-12-03-reception-places-every-inbound-message`), every thread has a request to belong to.

The guard is the kernel's, not a copy: its bounds, its subagent rule and its harness adapters already hold, and an engine condition is the extension point the kernel Decision made for exactly this. The binding is needed because a condition is given only the harness's session identifier (the kernel's `pattern:stop-guard-condition`), which the request log must never hold; kept on the machine and out of git, as the kernel keeps its own guard state (the kernel's `guideline:stop-guard` § What the Guard Remembers), it carries that identifier and the paths of the request logs without either reaching the record.

Compaction differs from a stop in one way that decides the hook: an automatic compaction can be the one Claude Code runs to recover at the context limit, where a refusal surfaces as an error, so it is never refused; what the hook can do there is shape the summary, which Claude Code allows through the hook's output (Hooks reference, Anthropic, https://code.claude.com/docs/en/hooks § PreCompact, read 2026-12-15). A manual compaction is a choice, so refusing it once, while the context is still whole, costs one repeat at most. It is refused whether or not a thread is only noted, because the open items may be ideas not yet noted at all; the refusal is remembered only until the next compaction goes ahead, so the offer is made before each manual compaction.

**When to revisit:** when threads are found lost despite the guard (a session that never noted them); when the count in replies is found to be noise; when OpenCode is found to offer a hook that can refuse compaction (`backlog:threads-in-opencode-before-compaction`); when the kernel's `guideline:stop-guard` § Subagents records that Claude Code gives a subagent's shell its own identity (it records this for OpenCode already); when the kernel offers a harness-neutral pre-compaction guard, which would replace the steward's own hook.

## Options Considered

### Threads as request-log events, guarded by an engine stop-guard condition (chosen)

**Advantages**

- One durable record: committed as written, shared across hosts, read by every later steward session.
- Reuses the kernel's guard, bounds and adapters with no kernel change.
- Each thread sits in the request whose conversation explains it.

**Disadvantages**

- A thread's moves are spread over the request logs a session used, so the guard reads each of them; a session that used many requests reads many logs at each stop.
- The guard needs a machine-local binding from the harness's session identifier, written by the commands; a command run outside a harness cannot bind, and warns.

### A ledger file per steward session, beside the request log

**Advantages**

- One file to read per session; no binding to the request logs.

**Disadvantages**

- A second store, with its own commit, sharing and merge rules, that must agree with the request log; a thread's context would be split from its request.
- A session's ledger would need a home in the group workspace outside any request's side branch, which nothing provides.

### Only a working agreement, with no guard

**Advantages**

- Nothing to build.

**Disadvantages**

- It rests on a model remembering, at the end of a long session or across a compaction, which is exactly where ideas are being lost now.

### Block every compaction while a thread is only noted

**Advantages**

- The strictest hold on context.

**Disadvantages**

- An automatic compaction can be Claude Code's recovery at the context limit, where a refusal surfaces as an error (Hooks reference, Anthropic, https://code.claude.com/docs/en/hooks § PreCompact, read 2026-12-15), so the guard would trap the session it is meant to protect.

## Consequences

- The steward has a new tool, `steward-threads` (`task threads`), four new request-log event kinds, and two registries, `registry:thread-states` and `registry:thread-destinations`.
- `.engine-stop-guard.yaml` declares `noted-threads`; `.claude/settings.json` gains a PreCompact hook and a SessionStart hook with the `compact` matcher, which the kernel's installer keeps (the kernel's `guideline:stop-guard` § Installing: other handlers are kept).
- `pattern:acting-as-the-steward` notes threads as they come up and ends each reply with the count.
- OpenCode has the guard and a plugin that adds the summary instructions to each compaction, which cannot refuse one; whether its summaries keep them is still open (`backlog:threads-in-opencode-before-compaction`).
- A kernel change would serve every engine better: a harness-neutral pre-compaction check that asks the same conditions as the stop guard. It is passed on as a request note in this request's report to the steward, not made here.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
