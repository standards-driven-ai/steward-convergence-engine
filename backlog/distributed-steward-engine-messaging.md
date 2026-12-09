---
backlog_item_uuid: dbc28afb-3fa5-46f9-832c-54bf701e133a
backlog_item_slug: distributed-steward-engine-messaging
title: "Steward and engine messaging across hosts: the transport seam and what today's design commits to"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-12-03
discovered_by: "A steward engine session, 2026-12-03"
trigger: "When an engine is to run on a host other than its steward's, or two groups' stewards are to exchange asks"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: a47a0798-1299-4795-9e53-03f69b431de2, record_title: "Engines coordinate only through the steward, and read one another's context through the context tool"}
  - {record_kind: decision, record_uuid: 05c2460e-4199-4a6b-a5e1-b1355438fe2c, record_title: "The steward and an engine exchange messages through a message queue; neither reads the other's transcript"}
  - {record_kind: decision, record_uuid: a7beb95a-8c83-4019-a707-f76a29ed004e, record_title: "A message is delivered at least once and acted on once"}
  - {record_kind: decision, record_uuid: 3472be2e-e819-4d76-ad71-e3b27bccd453, record_title: "A wake carries identifiers only, and each harness delivers it its own way"}
---

# Steward and engine messaging across hosts: the transport seam and what today's design commits to

## What

A steward and its engines will not always share a machine, and between groups stewards talk to stewards (`decision:2026-11-27-engines-coordinate-only-through-the-steward`). The maintainer ruled on 2026-12-03 that messaging across hosts need not be built now, but must be thought through far enough that the single-machine design is not redone. This item holds what a consideration of 2026-12-03 learned, the seam, and what the single-machine design must keep true. The single-machine design is now in draft Decisions of 2026-12-03, cited below; choosing a network transport is still open.

## Why It Matters

The single-machine design is a message queue of files. If engines or the steward ever touch those files directly, depend on a shared file system, or order messages by file time, every caller changes when a network arrives. Kept behind a tool with logical addresses, a network transport is an addition.

## Context to Resume

### The single-machine design

Each fact's home is its Decision:

- Messages, the message queue, streams, acknowledgements and the header: `decision:2026-12-03-messages-pass-through-a-message-queue`.
- Delivery and repeats: `decision:2026-12-03-a-message-is-delivered-at-least-once-and-acted-on-once`.
- The wake and its harness adapters: `decision:2026-12-03-a-wake-carries-identifiers-only`.
- The request log as events: `decision:2026-12-03-the-request-log-is-a-record-of-events`.
- The holder and its epoch: `decision:2026-12-03-one-steward-session-holds-a-request`.
- Keeping, resuming and succeeding sessions: `decision:2026-12-03-a-live-session-is-kept-while-its-context-is-useful`.

### What the single-machine design commits to

The maintainer ruled on 2026-12-03 that the request log must work across hosts later with no rewrite. What the Decisions above keep true for that:

1. **Logical addresses.** Callers name a request, an engine and a direction. No caller knows a path or a host.
2. **Each party writes only its own side, and only adds.** A sender adds messages, a receiver adds acknowledgements, the log adds events. Nothing another party wrote is moved or edited, so any store that holds files can carry it without conflicts.
3. **Self-contained messages.** Whatever a message references resolves through the transport or the git host, never a shared file system. An `ask` carries the request record's identifier and not its text, so a network transport must carry that record with the message or let the engine fetch it.
4. **Sender-minted time-ordered UUIDs.** Nothing depends on file times or directory order; order within a stream follows each sender's clock through its messages' UUIDs (the kernel's `decision:2026-12-09-queue-files-are-named-by-their-own-uuid-so-merges-never-conflict`).
5. **At least once, acted on once**, with effects whose identifiers derive from the message.
6. **A holder with an epoch** in every steward message. One machine grants it with an exclusive file; across hosts it needs a store where exactly one writer wins.
7. **The authentication field exists from the first message.** It stays empty on one machine, as the maintainer ruled on 2026-12-06, and is filled with the first transport that crosses machines (`backlog/message-authentication-across-machines.md`).
8. **The wake is separate from the transport**, per harness, so a remote engine is woken on its own host, and engines on different harnesses share one request.
9. **Machine-local values stay out of the record**, keyed by host beside it.
10. **A session can continue elsewhere only as a successor**, so nothing a session knows may live only in the session (`backlog/resuming-steward-sessions-after-a-restart.md`).

### A second seam of the same kind

Channels through which people reach the steward (the dedicated interface, chat, a spoken setup) sit behind adapters with the same guarantees and the same rule that no caller knows a path or a host (`backlog/spoken-and-multi-channel-steward-interaction.md`). Inbound messages wait with reception and then in a per-request inbound stream, so a network transport must carry three kinds of stream, not two, and a chat adapter running elsewhere is the first sender likely to be off the steward's host.

### The interface

`send`, `receive`, `acknowledge` (acted on, deferred or rejected), and `pending` (what decides whom to wake). The kernel would own the header, the kinds and the engine's tool, since every engine's signal format is the steward's input; the steward would own the request log, the session host and the holder.

### Transports considered, none chosen

| Transport | For | Against |
| --- | --- | --- |
| A git ref in a coordination repository (send is a push, receive is a fetch) | Already authenticated; works offline; a record by nature; a ref update lets exactly one writer win, which also serves the holder | Latency of a fetch poll or a webhook; history grows; personal data rules decide which repository may hold it |
| An HTTP relay the group runs | Low latency; simple | Something to host and secure; a second store that must agree with the record |
| A message broker | Built for at-least-once delivery | A standing service and a vendor in the path |
| The harness's own cross-machine messaging | Nothing to build | One harness only; passes through that vendor's servers; needs that vendor's sign-in; its cloud sessions cannot reply. At most a wake |

### What the harnesses offer (read at each owner's documentation on 2026-12-03)

- Claude Code delivers a message from one session to another and starts a turn in an idle receiver; same-machine delivery uses a per-session socket restricted to the operating-system user, and delivery to another machine goes "Through Anthropic servers, arriving over that machine's Remote Control connection" (code.claude.com/docs/en/cross-session-messaging). It queues at most 50 accepted messages, drops a held message after a five-minute dialog expiry by default, and documents no persistence. It is on by default, so today any engine session can list and message any other, which the hub Decision forbids and nothing yet prevents.
- Claude Code channels push events into a session from an MCP server but are a research preview; a custom channel needs a development flag and a confirmation at each launch, and "Claude Code doesn't acknowledge notifications" (code.claude.com/docs/en/channels-reference).
- OpenCode's server accepts `POST /api/session/{sessionID}/prompt`, which "Returns once the message is queued", and exposes a durable per-session event log (opencode.ai/docs/server, which calls the surface experimental).
- Remote Control gives a browser and mobile view of locally running Claude Code sessions on subscription plans, not with API keys (code.claude.com/docs/en/remote-control).

### Open questions

- Which store grants the holder across hosts. Until one does, each host's copy of a request's side branch (`decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request`) holds its own holder events, so two hosts can take the same epoch; once merged, the steward refuses such a request as unresolved.
- Whether stewards of different groups use the same interface as a steward and its engines, or a narrower one.
- How a remote engine obtains the request record an `ask` references, given that personal data may not enter an engine's repository.
- What authenticates an engine to a steward on another host, and who issues the key.

### Experiments

Run on 2026-12-03 (the steward-messaging experiments): posting to Claude Code's message socket from outside wakes an idle session but uses an undocumented message format (X2); a self-armed background wait wakes it using documented behaviour only (X3); blocking messages between sessions by setting has a cost either way (X8). Not yet run: the OpenCode wake (X7), and anything across two hosts.

## Intended Shape

- A check (a lint rule or a test) that no engine or steward code outside the transport names a queue path, and that nothing edits a file another party wrote.
- When the trigger fires: a Decision choosing the network transport and the holder's store, a second implementation of the interface, and the same message header unchanged.
