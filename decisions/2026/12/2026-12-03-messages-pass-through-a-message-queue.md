---
decision_uuid: 05c2460e-4199-4a6b-a5e1-b1355438fe2c
decision_slug: 2026-12-03-messages-pass-through-a-message-queue
title: "The steward and an engine exchange messages through a message queue; neither reads the other's transcript"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward and an engine exchange messages through a message queue; neither reads the other's transcript

## Challenge Statement

A steward that reads an engine session's transcript to learn where the work stands pays for every diff and tool result in it, and an engine has no way to say only what the steward needs. `decision:2026-11-27-engines-coordinate-only-through-the-steward` rules that an engine signals the steward and that every engine's signal format is the steward's input, but nothing said where a signal goes or how the steward answers. The first iteration runs on one device, yet a steward that succeeds will run over a network later, and the messaging has to work when the engines are first used rather than wait on a backlog item. A design chosen today that cannot cross machines would mean a rewrite.

## Decision

The steward and an engine exchange messages through a message queue per request and engine, with one stream each way, and neither reads the other's transcript. Each party only adds files to its own side; a message is one file with a fixed header and a short body of prose and references; an engine frames and checks its own messages; the kinds are a closed list; both parties reach the queue only through a tool, which belongs to the kernel.

The rules: `guideline:messages-between-steward-and-engines` § The Message Queue.

## Rationale

The foundation is built now with the future in mind and a goal of no rewrite: choices that support a steward running over a network are made today wherever that is easy. A queue of small messages, each party writing only to its own side, is such a choice. No two parties ever change the same file, which is what lets the same design run over a network or a shared repository later without change. One file per message, with a separate acknowledgement, needs no shared marker that a crash can leave wrong. And because messaging is needed as soon as engines are used, it is built now rather than deferred.

Against the single append-only file with a marker, the queue gives up one file read in order and gains crash safety: the marker is the weak point, and a trial showed how easily a line file is corrupted. Against the harness's own messaging, it gives up a ready-made mechanism and gains durability, the same behaviour on every harness, and a hub shape that keeps engines from messaging each other. A queue gives the steward exactly what an engine chose to say and nothing else, so neither party reads the other's transcript.

An engine frames its own messages because its messages are internal to the system. A member's request comes from outside, so the steward restates it to keep a request from carrying more weight than the standards. An engine's message is already written by a session working to the standards; with the framing standard and its closed question in the kernel, the engine checks itself and, if something is off, adapts before it sends. A restatement by the steward, found wrong afterwards, would need another round between the two sessions, a longer feedback cycle that is harder and more costly to recover from.

Authentication is left empty while messages stay on one machine, where the sender is already known; the field is in the header from the start so that adding it when messages cross machines changes no format.

The term "message queue" was chosen over "mailbox", the working term, because it is the usual name for a durable place where messages wait in order until a receiver acknowledges them, which is what this is.

**When to revisit:** if message traffic grows large enough that finding unread mail by comparison becomes slow; if engines' checked messages are still often misrouted; when messages first cross machines (authentication).

## Options Considered

### A message queue per request and engine, each party writing only its own side (chosen)

**Advantages**

- Nothing shared is ever edited; the same shape works on one machine and across hosts, so moving to a network needs no rewrite.
- A crash leaves either a whole message or none.
- The steward reads only what an engine chose to say, never a transcript.
- An engine checks and corrects its own message before sending, so a wrong message is caught at the cheapest point.

**Disadvantages**

- More files than one log; unread mail is found by comparing two sets.
- Every engine needs the kernel's tool and framing standard before the first routed request.

### One append-only file per engine per request, with a last-processed marker

One file per engine per request, holding only messages for the other party, with a poller that tracks a last-processed marker.

**Advantages**

- One file to read in order.
- Already a transport that can be swapped for a network one.

**Disadvantages**

- The marker is saved apart from the act it records, so a crash between the two repeats or skips a message. A writer that emits a line in two writes corrupts the file: 1,821 of 2,400 lines in a local trial on 2026-12-03.

### The harness's own messaging between sessions

**Advantages**

- Nothing to build on a harness that has it.

**Disadvantages**

- Not durable, bounded, different on every harness, and peer to peer, which `decision:2026-11-27-engines-coordinate-only-through-the-steward` forbids.
- Engines on different harnesses could not share a request.

### The steward restates each engine message, checked by a closed question

**Advantages**

- Every routed need is in the steward's words, as a member's request is.

**Disadvantages**

- Treats an internal message like an external request, though the engine already wrote it to the standards.
- A wrong restatement is found only after the engine has sent, and correcting it takes another exchange between sessions: a longer feedback cycle, harder and more costly to recover from.
- The engine, which knows what it meant, never checks it.

### The term

"Mailbox" was the working term, and not a preferred one. Alternatives weighed: **message queue** (chosen: the usual name for a durable place where messages wait in order until a receiver acknowledges them, which is what this is); **message log** (suggests a history nobody consumes); **inbox and outbox** (names each party's view, not the thing, and one launch harness already uses "inbox" for something else); **exchange** (vague); **channel** (already means the way a person reaches the steward).

## Consequences

- The kernel needs the header, the kinds, the framing standard with its closed question, and the engine's tool before the steward's first routed request.
- The steward's tool and the engine's tool are the only code that knows the queue's layout; a check enforces that.
- Acknowledged messages become part of the request's record (`decision:2026-12-03-the-request-log-is-a-record-of-events`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
