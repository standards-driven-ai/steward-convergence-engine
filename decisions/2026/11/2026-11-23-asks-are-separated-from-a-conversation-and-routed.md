---
decision_uuid: 29e6f2db-33d9-4508-9e56-23e8c99d4ec2
decision_slug: 2026-11-23-asks-are-separated-from-a-conversation-and-routed
title: "Asks are separated from a conversation and routed one by one"
record_schema_version: 1
scope: repository
decided_on: 2026-11-23
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Asks are separated from a conversation and routed one by one

## Challenge Statement

A request is not a discrete event. It may evolve while it is worked, related requests arrive before others finish, many people may join, and an engine that discovers it needs something has to be able to signal the steward without closing its work, as often as it needs to. Routing a whole conversation to one engine would send unrelated needs to the wrong place; waiting for a conversation to end would stall every ask in it. And if the steward decided how to orchestrate each request by open judgment, two sessions given the same request could orchestrate it differently.

## Decision

A request is an open conversation that is never done; the steward separates each ask out of it, splits an ask by result kind, keeps every part of a request together for the engine responsible, restates each ask as intent, and routes it to the one engine whose manifest produces its kind. Stating an ask back to the requester is an option set at initialization; an engine's signalled need becomes a new linked ask; a restated ask amends rather than replaces; clarifying questions are about the need; queue visibility needs a grant.

The rules: `guideline:routing` § Asks.

## Rationale

The steward's value lies in orchestration that does not vary from one session to the next. Classifying each ask to a result kind maps it to a standard that says which engine produces that kind, so routing follows the standards rather than an agent's judgment of the moment. That only works if the unit being classified is small enough to have one kind, which is why asks are separated out of the conversation.

Against treating a whole request as one routed unit, separating asks wins on every case the challenge names: an evolving request adds or amends asks instead of invalidating a routed unit, a request that spans disciplines yields one ask per discipline, and each ask can be finished on evidence and tracked on its own while the conversation goes on. The cost is a step that has to be done reliably, since two sessions could break a message down differently; that is the same consistency problem routing has, and it is met the same way, by classification checked against a corpus of expected results.

Restating each ask as intent, and keeping it with the request, gives every engine the whole context rather than a summary. Where a group turns it on, stating each ask back in the requester's words catches a misunderstanding before work starts and keeps internal vocabulary away from people who should not need to learn it. Amending rather than replacing keeps a small change from silently discarding everything else the member asked for.

**When to revisit:** if stating back asks, where it is on, proves to cost more attention than the misroutes it prevents; if an engine needs only its own parts of a request rather than the whole.

## Options Considered

### Conversation in, asks out (chosen)

The steward reads an open conversation and separates out each ask, which is classified, routed and finished on its own.

**Advantages**

- Evolving and overlapping requests are normal, not exceptions: a change becomes an amended or added ask.
- Each ask has one result kind, one engine and one end, so it can be finished on evidence and tracked.
- Classification maps each ask to an applicable standard, so orchestration is not left to agent judgment that could vary between requests.
- An engine can raise needs as often as it likes without closing its work.

**Disadvantages**

- The steward must break messages down reliably, which is itself a step two sessions could do differently, and so needs its own test cases.

### One request, one routed unit

The whole request goes to one engine and is closed when that engine finishes.

**Advantages**

- Simple to record: one request, one route, one end.

**Disadvantages**

- Breaks on evolving requests, since a change arrives after the unit was routed.
- Breaks on any request that spans disciplines, since one engine receives needs outside its discipline.
- Leaves the orchestration of a mixed request to whichever engine received it.

## Consequences

- The steward's records distinguish the conversation (messages), the ask (the routed unit) and the run (one engine session working an ask).
- The routing test corpus has to cover messages that hold several asks, not only single asks.
- The kernel's planned request record holds the request, its intents, intake attestations and check-completion attestations.
- Seeing the queue needs a capability in the kernel's capability registry; the kernel's grant work will add it.
- Whether engines called later in a chain see the original request is open (`backlog:request-context-across-engines`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
