---
decision_uuid: 1177b893-7db3-4111-9c33-3286dfe6448a
decision_slug: 2026-12-03-engine-sessions-run-interactively-in-auto-mode
title: "Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless

## Challenge Statement

`decision:2026-11-23-the-steward-routes-automatically` has the steward start engine sessions itself. How it starts them decides whether a session can ask a person, whether its hooks run, whether a person can look in to review or troubleshoot, which permission mode it works in, and which harness the whole design leans on. The method must not depend entirely on one harness: a better way on one harness is an adaptation for that harness, not the base.

## Decision

Engine sessions run interactively, in auto mode by default, in a session host a person can attach to, tmux for every harness; nothing runs headless. A session needing a person at its terminal signals `attention`, and a run records how it was started.

The rules: `guideline:engine-sessions` § Running a Session.

## Rationale

The steward starts sessions so that nobody has to, but a person must still be able to see into any of them, and nothing about how they run may depend on one vendor. That points to interactive sessions in a host any terminal harness can use.

- A headless run does not seem necessary, and it may not be ideal regardless of cost. It cannot ask a person, and one launch harness has announced that its headless mode will by default skip hooks, so the stop guard would not run. Reports read online say headless use consumes subscription usage more quickly and heavy use might flag an account; no source at the harness's owner confirms this, and none needs to be asked, since headless runs are avoided either way.
- tmux hosts any terminal harness and lets a person attach, so an advanced user can step into any session to review or troubleshoot it. Claude Code's own background sessions restore launch flags, which tmux with `--resume` does not: in a trial on 2026-12-03, resumed without its flags, a session fell back to asking permission for its first command. They also needed a setting to edit in place and ran a different program version than the terminal did. That is useful as an adaptation and unsuitable as the base.
- A subagent of the reviewing session is not headless, and a reader given only the diff stays blind to the change's intent, so the review battery keeps its blind readers without any headless run.
- Auto mode is the default because engine sessions are meant to work through to a result without stopping at every permission prompt; it is configurable for a group that wants another mode.

**When to revisit:** if a harness without an auto mode is added; if blind readers cannot be made to work without a headless run.

## Options Considered

### Interactive sessions in tmux, with harness hosts as adaptations (chosen)

**Advantages**

- One host for every harness; engines on different harnesses run the same way.
- A person can attach to any session to review or troubleshoot.
- Sessions can ask a person, and their hooks, including the stop guard, run.
- Blind readers run as subagents of the reviewing session, so nothing needs a headless run.

**Disadvantages**

- A dependency to install.
- tmux does not restore launch flags on resume, so they must be recorded and repeated.

### One harness's own background sessions as the host

**Advantages**

- A list, states, restart and flag restoration for free on that harness.

**Disadvantages**

- Nothing for any other harness; the design would depend on one vendor's preview feature.
- In trials it needed an extra setting to edit in place and ran a different program version than the terminal did.

### Headless runs

**Advantages**

- Simple to script.

**Disadvantages**

- Cannot ask a person.
- May skip hooks by default, so the stop guard would not run.
- No person can attach to review or troubleshoot.
- Reported, though unconfirmed, to consume subscription usage faster and to risk flagging an account under heavy use.

## Consequences

- The kernel's review battery must launch its blind readers as subagents of the reviewing session; any headless call it keeps is a kernel change to make.
- tmux becomes a declared dependency of the steward.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
