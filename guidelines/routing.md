---
guideline_uuid: 4e6377c0-93e7-44d8-8536-ad24165f97ca
guideline_slug: routing
title: "Routing Asks"
record_schema_version: 2
standing: active
governed_by:
  - {record_kind: decision, record_uuid: 29e6f2db-33d9-4508-9e56-23e8c99d4ec2, record_title: "Asks are separated from a conversation and routed one by one"}
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
  - {record_kind: decision, record_uuid: c1ba09d4-a998-4924-b1e3-04196f434075, record_title: "Sharing an ask's restatement with the member is an option, off by default, and never holds routing"}
  - {record_kind: decision, record_uuid: a47a0798-1299-4795-9e53-03f69b431de2, record_title: "Engines coordinate only through the steward, and read one another's context through the context tool"}
  - {record_kind: decision, record_uuid: 084cd483-12ee-4a30-a75a-f029fdc8ae5d, record_title: "Misroutes are recorded locally by default, and nothing is sent unless the group opts in"}
  - {record_kind: decision, record_uuid: db7b876a-1c84-4a06-a5e8-f419bf18d853, record_title: "Routing is checked against a corpus of expected routings and a second classifier, kept on evidence"}
  - {record_kind: decision, record_uuid: 85afb468-9423-43f6-a016-2d3cd9ed0bea, record_title: "A change needed in another repository reaches it through the steward"}
  - {record_kind: decision, record_uuid: fcb43fc7-0496-4ea6-9b3b-365b91f2242c, record_title: "A steward session acts only as the steward, and may look something up while no request is open"}
---

# Routing Asks

How the steward turns a conversation into asks, routes each to the engine that produces its result kind, checks its routing, and keeps engines coordinating only through it. Read it before changing how asks are separated, classified or routed, or how engines reach one another. Why: the Decisions in `related_records`.

## Asks

- A request is an open conversation in a channel. It is never done; it goes quiet.
- The steward separates each ask out of the conversation: one thing asked for, which is routed, worked and brought to an end on its own.
- An ask spanning more than one result kind is split into one ask per kind, ordered by what depends on what.
- Parts of a request are never split across instances of one engine: an engine receives every part of a request it is responsible for, because the connected context matters. For now, an engine the steward invokes directly receives the entire request; this may change.
- Each ask a member makes is restated as intent; this is mandatory. The request and its intent are recorded together and travel as a pair, so the full context is available. Each ask is then classified to one result kind and routed to the one engine whose manifest produces that kind.
- Sharing each ask's restatement with the requester, in the requester's own words with no identifier or list term the requester did not use, is an option the member sets at initialization (`set_at_initialization.share_restated_asks` in `registry:steward-configuration-options`; `guideline:initialization-and-installs` § Bringing a Steward Online). It is off by default.
- Sharing never holds routing. The steward routes the ask and reports the route without waiting for the requester to confirm the restatement; the requester intervenes if something goes awry. A confirmation the requester gives is recorded with the routing decision.
- A need an engine signals while it works becomes a new ask in the same conversation, linked to the ask it follows from, and is routed the same way. It is not restated: the engine framed it to the kernel's standard and checked it before sending (`guideline:messages-between-steward-and-engines` § The Message Queue). The engine keeps working.
- A restated ask amends the earlier ask rather than replacing it: if one aspect of one part changes, every other part and every untouched aspect stands. It replaces the earlier ask only when the member says so.
- Clarifying questions are about the need, never "kind X or kind Y". The steward helps a requester shape a request until it is clear; nobody needs training to use it.
- The steward tells a requester when an ask is queued. Seeing the queue requires a grant: in a large organization not everyone may see every kind of queued work (trading windows, for example).

## Routing Automatically

- The steward routes automatically from its first version. Nobody carries a brief, a path or a message from one session to another.
- A member describing a need to the steward in their own words is a request, not carrying.
- As it starts each run, the steward reports how it routed the ask: which ask, which result kind, which engine, and why. It does not wait for approval.
- The member may correct a route that is off. Each correction is recorded as a misroute (§ Misroutes and What Is Sent), and the ask is routed again as corrected.
- No provisional handler cards. The steward routes only to engines that publish a real manifest; an engine not yet on the kernel still carries one.
- An ask no engine produces is brought to the member: supply the result, change the ask, defer it, or bring a new engine online. Each is recorded as an `unproduced-kind` event (`registry:request-log-event-kinds`), so the steward counts them by kind.
- Routing is visible: every routing decision is a record in the request log, and the steward's interface shows it.

## The Routing Tool

- The steward session makes each routing decision. `steward-route` gathers what the decision needs and records it; its commands, arguments and exit codes are `pattern:steward-route-commands`, and the steps a session takes with it are `pattern:acting-as-the-steward`.
- It records only in the request log of the group workspace named when the steward was brought online (`guideline:initialization-and-installs` § Bringing a Steward Online), which this machine's kernel settings name (the kernel's `guideline:configuration` § This Machine's Settings). Nothing it writes lands in the steward's own repository: a group workspace that is, or holds, the steward's repository is refused.
- Every decision, every ask no engine produces, every correction, and every run started or stopped is an event of a kind in `registry:request-log-event-kinds`, shaped as `pattern:request-log-event`, and committed as it is written (`guideline:reception-and-the-request-log` § The Request Log).
- It routes only to an engine in this machine's engine catalog, and only for a result kind that engine produces. An engine reaches the catalog when it is read from its checkout with `engine-catalog read-engine <checkout>`, or with a published list through `engine-catalog fetch` (the kernel's `guideline:finding-what-other-engines-provide` § Before Building a Tool or a Standard for `read-engine`, § Fetching Catalogs for `fetch`).
- It starts, lists and stops the engines' sessions itself, through the session host, and reports the command to attach to each (`guideline:engine-sessions` § Running a Session). Only the session holding the request starts or stops one, as with every other write to it (`guideline:messages-between-steward-and-engines` § The Steward's Tool).

## Checking Routing

- **A routing corpus.** The maintainer writes requests with the routing each should get. They become a test suite, run selectively when routing changes: the cases a change touches. The corpus is the maintainer's private material and lives in the maintainer's workspace.
- **A second classifier, side by side.** Each ask is classified twice: by the intake session's model and by a closed-question service. Both results are logged. The second classifier is kept if it helps and dropped if it does not. Whether to run it, and how many classifiers run, is configurable.
- **Disagreement asks.** When the classifications disagree, the steward asks the requester clarifying questions before routing the ask.

## Misroutes and What Is Sent

- The steward records misroutes locally by default: each ask that went to the wrong engine, bounced or was corrected by the member, with the classification, how the kind was confirmed, and where it ended up.
- It records merge-conflict bottlenecks locally by default (`guideline:merging-and-changes` § One Pull Request per Request per Repository).
- It sends nothing anywhere by default.
- When the steward meets routing challenges, such as a misroute rate above the group's setting, it may invite the group to share anonymous routing activity. Sharing starts only if the group opts in, in the workspace named at initialization.

## Engines Coordinate Only Through the Steward

- **Only the steward routes.** Engines never ask, instruct or message one another. An engine that needs another discipline's result signals the steward (`guideline:messages-between-steward-and-engines` § The Message Queue), which opens and routes a new ask.
- **Reading is not routing.** An engine may read another engine's context: its standards, its Decisions, its published results. It does so through the context tool, `engine-context-retrieval`, never by searching or opening the other repository's files directly.
- What an engine may not read is another engine's work in flight or its message queue. If it needs something that is not yet a result, that is a need, and it signals it.
- Messaging between engine sessions is forbidden by instruction and looked for by a review check. It is not blocked by a harness setting for now, since no session attempted it and each setting tried has a cost.
- An engine's instructions name the context tool as the way to look at another engine and forbid reading another repository's files directly, so the first reach is the permitted one.
- A direct read is not refused by a permission setting while instructions keep sessions to the tool. A review check looks for direct reads; the first one seen in real work adds the refusal to every engine's permissions.
- Between groups, stewards talk to stewards, never to another group's engines.
- The steward supplies what only coordination can: routing an engine's needs, carrying the entire request, with its intent, into the session that writes the change, integrating several engines' branches into one pull request, and tracking the whole to completion.
- An engine used directly, without a steward, still works for its own discipline, with fewer capabilities: nothing routes its needs to other engines, and a cross-discipline request has to be split by the person using it.

## Acting Only as the Steward

Draft until `decision:2026-12-15-a-steward-session-acts-only-as-the-steward` is ratified.

- A steward session acts only as the steward: it receives, routes and tracks asks, and the session of the repository that owns each result does the work.
- It never edits, commits or ratifies another repository's own content, and never merges there unless the group has set `other.pull_requests_merged_by` to `steward` (`guideline:merging-and-changes` § Who Merges). Its own operational records, the request log and the message queue in the group workspace, are the exception: its tools commit them (`guideline:merging-and-changes` § What the Steward Commits Directly).
- It briefs no agent outside the request log (§ Routing Automatically). Every ask, the kernel's and the standards repository's included, is opened, routed and tracked through its tools.
- While no request is open, it may look something up to answer the member, for example by reading a workspace, changing nothing. A lookup is not an ask and writes no event.
- Once a request is mixed in (the member asks for something to be done, or a lookup turns into an ask), it returns to steward mode: the request is opened or placed (`guideline:reception-and-the-request-log` § Reception), and every rule here applies.

## A Change Needed in Another Repository

- An engine that finds a change needed in another repository passes a request for that change to the steward.
- The steward passes it to where it belongs: the kernel, the standards layer or any other repository.
- Where that repository is not available locally, the steward opens an issue on it.
