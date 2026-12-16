---
backlog_item_uuid: 811cafe4-6a8d-4d5e-b079-a344910781ac
backlog_item_slug: stable-question-ids-across-turns
title: "A question keeps one stable identifier across turns until it is answered"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "The next change to how the steward or an engine asks the member questions"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
---

# A question keeps one stable identifier across turns until it is answered

## What

A question the steward or an engine asks a member keeps one stable identifier from the turn it is first asked until it is answered, however many turns pass and whichever session repeats it. Each question is asked concisely, with its full context, so it can be answered without the conversation around it.

## Why It Matters

A question renumbered each turn ("Q1" one turn, "Q3" the next) cannot be answered by reference, and an answer can attach to the wrong question. A question without its context forces the member to reconstruct it.

## Context to Resume

- Where it came from: the maintainer's steward request of 2026-12-15 (request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`); the steward's brief to the sessions it dispatched for that request already asks for a stable identifier on each question, but no tool mints or keeps one.
- **Defined target:** a question is a record in the request log (an event kind such as `question-asked`, with `question-answered`), its identifier minted once by the tool, carried in every message that repeats it, and listed among the request's open questions and whom each waits on (`guideline:reception-and-the-request-log` § The Request Log names these as part of a request's entry). Each question states its context, its options and a recommendation, in that order, and fits in a few lines.
- **Known gap meanwhile:** questions live in conversation text and in pull request bodies; their identifiers are typed by the session and can drift between turns.
- **Related:** `guideline:channels-identity-and-presentation` (the light presentation standard for messages to members), `backlog:talking-with-the-steward-outside-a-terminal-session`.

## Intended Shape

Question events in the request log, a `task route`-style command to ask, list and answer them, a presentation rule for how a question is written, and tests that a repeated question keeps its identifier.
