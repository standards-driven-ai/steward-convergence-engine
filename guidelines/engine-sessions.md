---
guideline_uuid: 6d964e2e-4ded-43ff-b983-c3e3212f4887
guideline_slug: engine-sessions
title: "Engine Sessions"
record_schema_version: 1
standing: active
related_records:
  - {record_kind: decision, record_uuid: 1177b893-7db3-4111-9c33-3286dfe6448a, record_title: "Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless"}
  - {record_kind: decision, record_uuid: da418221-7e48-49d4-a8cb-da4c906c4b71, record_title: "A live session is kept while its context is useful; a successor starts from the record only when nothing would be lost"}
---

# Engine Sessions

How the steward starts, hosts, keeps, resumes and retires the sessions that do a request's work. Read it before changing how sessions are launched, hosted or handed over. Why: the Decisions in `related_records`.

## Running a Session

- An engine session is **interactive**. Nothing the steward or an engine starts runs headless, the review battery's blind readers included: they run as subagents of the interactive session that runs the review, each given only the diff.
- An engine session runs in the harness's **auto mode** by default. A group may configure another mode.
- Sessions run in a **session host** with four operations: start, list with state, give the command to attach, stop. tmux is the host for every harness. Where a harness has a host of its own with something tmux lacks, using it is an adaptation for that harness behind the same four operations.
- A session waiting on a prompt only a person at its terminal can answer reports itself with an `attention` signal sent by a hook. The steward tells the person which session to attach to. The steward never answers the prompt.
- A run records its harness, its host and the exact command and flags it was started with, because a harness may not restore them.

## Keeping a Live Session

- **Order of preference** when work on a request continues: the live session; the same session resumed on its host; a successor started from the record.
- **Nothing a session knows may exist only in the session for long.** A session commits as it goes, sends a signal when its state changes, and records what it learned that the next reader needs. The stop guard makes a session that is about to stop account for work in its worktree that is uncommitted, commits not yet pushed, and signals not yet sent.
- **A session may be retired only when** it is idle, its asks have ended, and a **handover check** by the tools finds nothing outside the record: a clean worktree, nothing unpushed, no unsent signal, no unacknowledged mail, no open obligation. Otherwise it is kept, or resumed.
- **A session that ended unexpectedly is resumed**, with the command and flags it was started with, because its saved conversation may hold what the record lags. A successor is used only when the saved conversation cannot be reached, as on another host, and the handover check's findings are then reported to the person as possibly lost work.
- **A successor needs no transcript.** It starts from the request record, the message queue and the branch.
- **After a restart, sessions are brought back as needed**: when one has mail to read or a person opens it. A manual command comes first, then the same at login, then the interface.
