---
decision_uuid: f692442e-1728-4c8f-b50e-a57e2128a4fa
decision_slug: 2026-12-03-one-steward-session-holds-a-request
title: "One steward session holds a request at a time, and a repeated effect is harmless"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# One steward session holds a request at a time, and a repeated effect is harmless

## Challenge Statement

If two steward sessions work one request, a signal can be handled twice: two asks opened from one need, one branch integrated twice. Many steward sessions per request looks like a mistake, and a mechanism that prevents double-processing is needed. A lock that expires on a timer would take a request away from a live session, which `decision:2026-12-03-a-live-session-is-kept-while-its-context-is-useful` rules against.

## Decision

At most one steward session holds a request at a time, recorded as an event, with an epoch raised on each change of holder that engines use to refuse stale messages. The hold passes only by handover or when the holder is shown gone, and any effect of handling a message carries an identifier derived from it, so a repeat is harmless.

The rules: `guideline:messages-between-steward-and-engines` § Holding a Request.

## Rationale

The epoch protects against a stale holder that does not know it was replaced; derived identifiers protect against the same holder doing a thing twice after a crash. Together they prevent double-processing without requiring that a second session can never exist, which no mechanism on a personal machine can truly guarantee.

A session that holds the requests opened in it keeps the context the member has been building, which `decision:2026-12-03-a-live-session-is-kept-while-its-context-is-useful` says to keep, and every wake re-reads a whole context, so fewer sessions cost less. A session of its own for every request would separate contexts the member is building together and pay for each extra session's load and wake; handing a request to its own holder when the member asks, or when the context grows too large, keeps that option where it helps.

The term is "holder" rather than "lease" because a lease suggests expiry by time, and this hold does not expire.

**When to revisit:** if requests need several steward sessions working at once, which is left to explore later.

## Options Considered

### A holder with an epoch, and effects that repeat harmlessly (chosen)

**Advantages**

- Covers both a stale holder and a repeated act; the same on one host or many.
- Never takes a request from a live session, so cached context is kept.
- One session can hold several requests, keeping the member's conversation together.

**Disadvantages**

- Every effect needs a derived identifier.
- A gone holder is replaced only once its absence is shown and its work accounted for, not automatically on a timer.

### A lease that expires on a timer

**Advantages**

- A dead holder is replaced without anyone acting.

**Disadvantages**

- Takes a request from a slow but live session, losing its context.
- Depends on clocks agreeing across hosts.

### A steward session of its own for every request

**Advantages**

- Each request's context is separate.

**Disadvantages**

- The member's conversation is split across sessions, and each extra session costs a context to load and to wake.

### A claim per message, any session may take one

**Advantages**

- Several sessions can share a request.

**Disadvantages**

- A request's context is spread across sessions, which `decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed` avoids for engines and which costs a context each.

## Consequences

- An engine's tool must remember the newest epoch it has seen for each request.
- A restart must restore who holds what before anything is handled.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
