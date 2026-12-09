---
guideline_uuid: 887927c2-2179-41ac-97af-898c571737ae
guideline_slug: messages-between-steward-and-engines
title: "Messages Between the Steward and Engines"
record_schema_version: 1
standing: active
related_records:
  - {record_kind: decision, record_uuid: 05c2460e-4199-4a6b-a5e1-b1355438fe2c, record_title: "The steward and an engine exchange messages through a message queue; neither reads the other's transcript"}
  - {record_kind: decision, record_uuid: a7beb95a-8c83-4019-a707-f76a29ed004e, record_title: "A message is delivered at least once and acted on once"}
  - {record_kind: decision, record_uuid: 3472be2e-e819-4d76-ad71-e3b27bccd453, record_title: "A wake carries identifiers only, and each harness delivers it its own way"}
  - {record_kind: decision, record_uuid: f692442e-1728-4c8f-b50e-a57e2128a4fa, record_title: "One steward session holds a request at a time, and a repeated effect is harmless"}
---

# Messages Between the Steward and Engines

How the steward and an engine exchange messages: the queue and its files, delivery, waking a session, and which steward session holds a request. Read it before changing the message queue, its tools, its kinds or how a session learns of mail. Why: the Decisions in `related_records`.

## The Message Queue

- The steward and an engine exchange **messages**. Neither reads the other's transcript. Reading one stays possible for a person troubleshooting and is never required.
- Messages wait in a **message queue**: one per request and engine, with one **stream** in each direction. A queue belongs to a request and an engine, not to an ask: an engine receives every part of a request it is responsible for, in one session (`guideline:routing` § Asks).
- Each party only ever adds files to its own side. The sender adds a message; the receiver adds an **acknowledgement** naming the message and what was done with it (acted on, deferred with a reason, or rejected as unreadable). Nobody moves or edits a file another party wrote. Unread mail is the messages with no acknowledgement.
- A message is one file, written whole and then put in place. Its shape (the header the tools write, the body, each kind's fixed fields and what never belongs in a message) is the kernel's `pattern:engine-message`. Where a message carries a person's words it records their origin (`guideline:channels-identity-and-presentation` § Channels and Identity); authenticating messages that cross machines: `backlog:message-authentication-across-machines`.
- A steward message that changes what is wanted states the change with an example of each rule it adds, and never copies the request's own words from the request record.
- **An engine frames its own messages and checks them before sending** (the kernel's `guideline:engine-messages`). The steward routes a message that passed as framed and never restates it.
- **The message kinds** (who sends each, when it wakes the receiver, and whether it must be read before the receiver stops) are the kernel's `registry:message-kinds`, read at the pinned kernel.
- Both parties reach the queue only through a tool that takes a request, an engine and a direction; no session names a path or a host. The queue's layout and transport are the kernel's (`convergence_engine_kernel.messages`); the engine's tool is `engine-signal`.
- With no steward present the engine's tool still succeeds (`guideline:engine-messages` § Using engine-signal).

## Delivery

- **At least once.** A message stays unread until the receiver's tool records an acknowledgement for it (§ The Message Queue). A crash before that means it is offered again.
- **Acted on once.** The receiver's tool refuses to act on a message identifier it has already acknowledged. What a message causes carries an identifier derived from the message's own, so a repeat produces the same thing and not a second one (§ Holding a Request).
- **Order within one stream only**, by the time-ordered UUID that names each message (the kernel's `guideline:engine-messages` § Where Messages Are Kept). Nothing is ordered across streams or across engines.
- **A reply the sender needs is a message** that names the one it answers.
- **Unreadable mail is rejected** by the tool, with a rejection the sender can see. It never becomes an obligation of the session.
- **Loss is loud.** The steward's log shows every message not yet acknowledged and for how long. A message still to arrive by a later merge is not detected, and a later one may be acted on first (the kernel's `decision:2026-12-09-queue-files-are-named-by-their-own-uuid-so-merges-never-conflict` § Consequences; `backlog:queue-detects-a-message-still-to-arrive`).

## Waking a Session

- **A wake is one constant sentence with validated identifiers** and nothing else: that there is unread mail for a request, and the command that reads it. The session reads the content from its queue through the tool. A test asserts no other text can reach the wake.
- **Working sessions learn of mail at turn boundaries**, through the stop guard both launch harnesses already have: a kind `registry:message-kinds` marks as read before stopping is an obligation the session closes by acknowledging or deferring it. This needs nothing harness-specific.
- **Idle sessions are woken through an adapter for their harness**, behind one interface. The interface, the queue and the log name no harness; a run records which harness it uses, so engines on different harnesses share one request.
- **On Claude Code the adapter is a wait the session arms itself**: a background command that blocks until mail arrives, then exits with the wake sentence. The stop guard requires it to be armed. Posting to the session's message socket from outside is not built until the harness's owner documents its message format (`backlog/message-socket-wake-awaits-a-documented-format.md`).
- **Each kind declares its wake** in `registry:message-kinds`.
- **Nothing is ever typed into a session's terminal** to deliver a message or a wake.

## Holding a Request

- At most one steward session **holds** a request at a time. The holder is recorded as an event (`guideline:reception-and-the-request-log` § The Request Log).
- One steward session may hold several requests: those opened in it. A request is handed to a holder of its own when the member asks, or when the session's context grows past a size the group sets.
- Each change of holder raises the request's **epoch**. Every message the steward sends carries the epoch, and an engine's tool refuses a message whose epoch is older than the newest it has seen.
- The hold does not expire by time. It passes when the holder hands it over, or when the holder is shown to be gone and its work is accounted for (`guideline:engine-sessions` § Keeping a Live Session).
- **A repeated effect is harmless.** Whatever handling a message creates (an ask from a `need`, an integration of a branch) carries an identifier derived from the message, so handling it twice yields one thing (§ Delivery).
- Reception holds its own place the same way, one per group (`guideline:reception-and-the-request-log` § Reception).
- On one machine the holder is granted by an exclusive file. Across hosts it is granted by whatever store both can reach that lets exactly one writer win. The message format is the same in both cases.

## The Steward's Tool

`steward-messages` (`task messages -- …`) is the steward's side of one request's queue, kept with the request log in the group workspace, which it finds as `steward-route` does (`guideline:routing` § The Routing Tool). Every command that writes requires the session to hold the request (`--session-uuid`, the steward session's UUID: `guideline:reception-and-the-request-log` § The Request Log), so a replaced session writes nothing, and each write is committed as it is made.

- **`environment`** prints what an engine session for the request is started with: `STEWARD_MESSAGE_QUEUE`, the queue's address, and `STEWARD_REQUEST_ID`. The session host sets both for every engine session it starts; the kernel's `engine-signal` finds the queue from them.
- **`hold`** takes the hold. Each new holder is an event `holders/{request}/{epoch}-{holder_event_uuid}.yaml` in the request log, created by only one writer, which raises the epoch; a session already holding keeps its epoch.
- **`mail`** lists engines' unread messages in each stream's order, and rejects unreadable mail with an acknowledgement the engine sees.
- **`ack ENGINE MESSAGE --note`** and **`defer ENGINE MESSAGE --reason`** close a message. **`send ENGINE KIND --body`** sends one of the steward's kinds, carrying the epoch, only to an engine in this machine's engine catalog (`--cache`).
- **A message whose `framing_check` is `failed` is not routed.** `ack` refuses it; **`ask-back ENGINE MESSAGE --question`** replies with a `question` naming it in `reply_to` and asking what it falls short on, then acknowledges it as not routed. A repeat finds the reply already sent and sends none.

The tool reads and writes the queue through the kernel's transport, and takes the kinds each side sends from `registry:message-kinds` at the pinned kernel. The one part of the layout it reads itself is the list of engines with a stream for a request, which the kernel's transport does not offer.
