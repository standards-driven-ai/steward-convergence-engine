---
decision_uuid: da418221-7e48-49d4-a8cb-da4c906c4b71
decision_slug: 2026-12-03-a-live-session-is-kept-while-its-context-is-useful
title: "A live session is kept while its context is useful; a successor starts from the record only when nothing would be lost"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct, efficiency]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A live session is kept while its context is useful; a successor starts from the record only when nothing would be lost

## Challenge Statement

Sessions end: a machine restarts, a process is stopped, a person closes a terminal. The first proposal treated every session as disposable, to be replaced by a successor started from the record. As a universal rule that fails: the record does not always match a session's latest state, and work must not be lost; sessions use prompt caching, so a live session holds context a successor would pay to rebuild. After a restart the steward also needs a way to bring back the sessions for active requests.

## Decision

Work on a request continues in the live session, then the same session resumed, then a successor from the record. A session keeps nothing only in itself for long, is retired only when a handover check finds nothing outside the record, and is resumed if it ended unexpectedly.

The rules: `guideline:engine-sessions` § Keeping a Live Session.

## Rationale

Two things must not be lost when work continues: what a session knows that the record does not yet hold, and the cached context a session has already paid for. A session is therefore disposable only when it is idle, finished, and holds nothing relevant outside the record; treating every session as disposable leads to waste and risks losing work. The record still has to be good enough for a successor, because a session on another host or a lost machine cannot be resumed.

Trials on Claude Code on 2026-12-03:

- Resumed with its flags, a session reached its first action having written almost nothing new to the cache; a successor wrote 17,000 to 19,000 tokens first. Over the whole remaining task the two cost about the same, and both finished it.
- Resumed without its flags, a session lost its permission mode and stopped at a prompt.
- Three successors given the same queue and branch all finished, committed and reported; one diverged from the other two in behaviour, on a single ambiguous word in an amendment. A session that was present when the word was discussed would not have had to guess.

So continuity is cheaper to start and safer for meaning, and a successor is a sound fallback only where the record is complete.

**When to revisit:** when sessions run on more than one host; if the cost of keeping idle sessions is measured and found high.

## Options Considered

### Keep, then resume, then succeed; retire only on a clean handover (chosen)

**Advantages**

- Uses cached context, which is cheaper to start from than a successor's rebuild.
- Loses nothing the record lacks, and reports what may be lost when a successor is unavoidable.
- Keeps meaning that was settled in conversation, which a successor might read differently.

**Disadvantages**

- Needs a handover check and recorded launch commands.
- Idle sessions are kept, at whatever that costs.

### Every session disposable

**Advantages**

- One path; works on any host.

**Disadvantages**

- Wastes cached context that a live session already paid for.
- Loses whatever the record lagged behind the session.
- Successors can diverge on what was settled only in conversation.

### Resume everything at boot

**Advantages**

- Everything as it was, with nothing to decide.

**Disadvantages**

- Pays to reload every conversation at once, including those with nothing to do.

## Consequences

- The handover check and the stop-guard condition are new tools.
- A run's record must hold its launch command and flags (`decision:2026-12-03-engine-sessions-run-interactively-in-auto-mode`).
- Resuming on another host stays a successor until a harness supports moving a conversation.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
