---
backlog_item_uuid: 19176aba-9ae4-49c7-b503-2849ae73033f
backlog_item_slug: resuming-steward-sessions-after-a-restart
title: "Resuming the steward's work on active requests after a restart"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-03
discovered_by: "A steward engine session, 2026-12-03"
trigger: "When the steward first keeps a request in flight across a session, or a restart loses work in flight"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 3ed2e137-d796-4ffe-ac6b-65b7203e211a, record_title: "The steward routes automatically; nobody carries work between sessions"}
  - {record_kind: decision, record_uuid: da418221-7e48-49d4-a8cb-da4c906c4b71, record_title: "A live session is kept while its context is useful; a successor starts from the record only when nothing would be lost"}
  - {record_kind: decision, record_uuid: f692442e-1728-4c8f-b50e-a57e2128a4fa, record_title: "One steward session holds a request at a time, and a repeated effect is harmless"}
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
---

# Resuming the steward's work on active requests after a restart

## What

After the machine restarts, the steward's work on requests still in flight has to continue: the steward's own sessions and the engine sessions tied to each request. The maintainer set the order on 2026-12-03: a manual command first, then automatic at boot, then paired with a desktop and perhaps mobile interface for talking to the steward; and, once engines are distributed, continuing on another host. Nothing does any of this yet.

## Why It Matters

`decision:2026-11-23-the-steward-routes-automatically` rules that nobody carries work between sessions. A restart that leaves the maintainer reopening sessions by hand and telling each where it was is carrying. Work that was ready but unreported at the moment of a restart is silently stranded unless something looks for it.

## Context to Resume

The rule is now a draft Decision: `decision:2026-12-03-a-live-session-is-kept-while-its-context-is-useful`. What remains here is building it.

### The ruling that reshapes the item

The consideration first proposed that every session is disposable. The maintainer ruled on 2026-12-03 that this is wrong as a universal rule: a live session with useful cached context is preferred, then the same session resumed, then a successor; a session is retired only when idle, finished and holding nothing outside the record; and work must never be lost because the record lagged the session. The Decision above holds the rule. On another host there is no resume, only a successor.

### What the harnesses do (read at each owner's documentation on 2026-12-03)

- Claude Code keeps each conversation as a local file and resumes it with `claude --resume <session-id>` from any directory on the machine. Launch flags such as MCP configuration, extra settings, added directories and tool access are not restored and must be passed again. Background commands and monitors are not restored. Two processes resuming one session "both write to one transcript" and messages can go missing (code.claude.com/docs/en/sessions).
- The saved file's format "is internal to Claude Code and changes between versions" (same page), so moving it to another host and resuming there is not a supported path.
- Resuming a long conversation after a long break can show a "Resume this conversation?" dialog estimating "the share of your 5-hour usage limit that the saved conversation alone would use" (same page). Resuming every session at boot would pay that for each, and an unattended resume may wait on the dialog.
- Claude Code's background sessions (a research preview) are run by a supervisor; "Shutting down or restarting your machine stops running background sessions", and attaching or replying afterwards restarts one from its saved conversation. They "consume your subscription usage the same as interactive sessions" (code.claude.com/docs/en/agent-view).
- A session's identifier changes on `/clear`, so a run must record a list of identifiers, newest last, and not one.
- OpenCode documents no way for a session's shell commands to learn the session's identifier (the kernel's `docs/harness-support.md`, note 2), so whatever launches an OpenCode session must record it.
- Remote Control already shows locally running Claude Code sessions in a browser and a mobile app, on subscription plans (code.claude.com/docs/en/remote-control). It covers one harness and passes through that vendor's servers, so it informs the interface and does not replace it.

### What a run must record for any of this to work

Per request and engine: the asks it holds, its state, its branch and worktree, the harness, the harness session identifiers, the host, where it is hosted and how to attach, the exact launch command and flags, and its mail position (unread in each direction, the oldest unread, the last message UUID acknowledged). The request record lives in the group workspace; machine-specific values stay in git-ignored runtime state beside it.

### The holder

`decision:2026-12-03-one-steward-session-holds-a-request`: a holder with an epoch, no expiry by time. A restart must restore who holds what, and reception's own place, before anything is handled (`decision:2026-12-03-reception-places-every-inbound-message`).

### Options considered

Weighed in the Decision above: keep, resume, then succeed (chosen); every session disposable; resume everything at boot.

### Experiments

Run on 2026-12-03 (the steward-messaging experiments, X5 and X6):

- `--resume` with the launch flags repeated continued the work with almost nothing new written to the cache; without them the session lost its permission mode and stopped at a prompt. No confirmation dialog appeared on resume.
- A successor wrote 17,000 to 19,000 tokens to the cache before its first action; over the whole remaining task resume and successor cost about the same, and both finished.
- Claude Code's own background host restored the launch flags by itself; it needed a setting to edit in place and ran a different program version than the terminal.
- Three successors from the same queue and branch all finished; one diverged in behaviour on one ambiguous word in an amendment.
- The resumes followed within minutes, so the cache was warm. The cost of resuming after a real restart, with a cold cache, is not measured.

Not yet run: ending a session with uncommitted work and unsent signals, and measuring what a resume and a successor each recover (framed as X16 in the consideration's report).

## Intended Shape

1. **A handover check** in the tools: a clean worktree, nothing unpushed, no unsent signal, no unacknowledged mail, no open obligation. A session is retired only when it passes.
2. **A stop-guard condition** that makes a session about to stop account for uncommitted work, unpushed commits and unsent signals.
3. **A manual command** (`steward-resume`): lists active requests, each run, its state and unread mail; restores holders; brings a session back when it has mail or a person opens it, or all with a flag; resumes with the recorded command and flags where the conversation is present, and starts a successor otherwise, reporting what the handover check could not account for.
4. **The same at login**, through the operating system's service manager.
5. **The interface**, after launch, reads the same request log.
6. **Another host**: a successor from the record, once messaging crosses hosts (`backlog/distributed-steward-engine-messaging.md`).
