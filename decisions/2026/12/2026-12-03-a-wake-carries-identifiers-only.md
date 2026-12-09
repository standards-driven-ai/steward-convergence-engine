---
decision_uuid: 3472be2e-e819-4d76-ad71-e3b27bccd453
decision_slug: 2026-12-03-a-wake-carries-identifiers-only
title: "A wake carries identifiers only, and each harness delivers it its own way"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A wake carries identifiers only, and each harness delivers it its own way

## Challenge Statement

A queue is no use if a session must spend tokens looking in it. A token-free poller that hands new messages to the steward was the first idea. Noticing a new file is trivial (about three microseconds a check in a local trial); the problem is getting the news into a running session, which every harness does differently, and whatever path can put text into a session is a path for injecting instructions. The method also must not depend entirely on one harness: a group may run one engine on one harness and another on a different one, for model variety, and they must still share a request.

## Decision

A wake is one constant sentence with validated identifiers. Working sessions learn of mail at turn boundaries through the stop guard; idle sessions are woken through a harness adapter behind one interface, on Claude Code a wait the session arms itself; nothing is typed into a terminal.

The rules: `guideline:messages-between-steward-and-engines` § Waking a Session.

## Rationale

Two concerns govern a wake: it must carry nothing an attacker could use to steer a session, and it must not tie the design to one harness. A constant sentence with validated identifiers carries no content, so nothing in a message ever travels the injection path; the session reads the content itself, through the tool, as data. Turn-boundary delivery through the stop guard needs nothing harness-specific, and the one harness-specific piece, waking an idle session, sits behind an interface, so a better way on one harness is an adaptation and not the base. Against a poller that hands content to the session, this costs an adapter per harness and gains a closed injection path; against typing into a terminal, it gains a path that cannot answer a dialog by accident.

Trials on Claude Code on 2026-12-03:

- The self-armed wait cost no tokens in 31 idle minutes, woke the session a median 0.53 seconds after mail arrived, and was re-armed after 20 of 20 wakes. It uses only documented behaviour and kept working under every messaging setting tried.
- Posting to the message socket also woke an idle session, but the message format is not documented and had to be read out of the installed program; one setting drops such posts silently.
- The stop-guard condition delivered one message and a burst of twelve before the session stopped, with one continuation each, and released a session whose mail could not be closed.
- Typing into a terminal answered an open permission dialog and an open plan approval with their defaults, and silently extended a half-typed prompt.
- A woken turn re-reads the session's whole context: about 137,000 to 170,000 cached tokens a wake in these trials. Hence wakes are few and shared.

The self-armed wait is used on Claude Code because it relies only on documented behaviour. The socket post works but depends on a format read out of the installed program, which could change without notice; work proceeds on the wait, and the backlog item makes sure the socket path is built once its format is documented.

**When to revisit:** when the OpenCode adapter is tested; if a harness documents a message socket; if the self-armed wait proves unreliable over days.

## Options Considered

### A constant wake, turn-boundary delivery, and one adapter per harness (chosen)

**Advantages**

- No content on the injection path.
- Works on a harness with no special support at all, through the stop guard.
- Engines on different harnesses share one request; a better way on one harness is only an adaptation.
- On Claude Code the self-armed wait costs no tokens while idle and uses only documented behaviour.

**Disadvantages**

- An adapter to write and test for each harness.
- A session must arm its own wait, which the stop guard has to enforce.

### A poller that hands message content to the session

**Advantages**

- One step; the session receives the message without reading its queue.

**Disadvantages**

- The content of any message becomes text injected into a session.
- Each harness accepts text differently, so the poller would be written per harness anyway.

### Typing into the session's terminal

**Advantages**

- Works with any terminal program.

**Disadvantages**

- Answers whatever dialog is open, such as a permission prompt or a plan approval, with its default.
- Silently extends a half-typed prompt.
- Puts message text on the injection path.

## Consequences

- A watchdog is needed: the steward's log knows when mail that should wake has sat unacknowledged, and says so.
- The cost of a wake argues for few, short-lived or well-cached sessions (`decision:2026-12-03-a-live-session-is-kept-while-its-context-is-useful`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
