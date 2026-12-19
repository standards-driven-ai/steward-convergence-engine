---
backlog_item_uuid: 7387af81-2779-41ea-a9bd-cb15e1e8ccbd
backlog_item_slug: open-questions-in-one-place
title: "Every open question for a member, across pull requests and repositories, in one view"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-12-15
discovered_by: "The maintainer's answers in steward request 01a27cc1-6a21-72aa-b14b-cdf3a0253245, 2026-12-15"
trigger: "When a member has open questions in more than one pull request or repository"
concerns: [session-conduct]
related_records:
  - {record_kind: backlog_item, record_uuid: 716dfe60-b449-4182-a1e5-f425aa0e31de, record_title: "A member interface: a view over all efforts, and messages as cards"}
  - {record_kind: decision, record_uuid: 253f553a-576e-445f-94b0-675a2291bf86, record_title: "The steward's messages to members follow a light presentation standard, unchecked by default"}
---

# Every open question for a member, across pull requests and repositories, in one view

## What

The steward gathers every open question for a member, across all pull requests and repositories, into one view, so the member never hops between pull requests to find what waits on them. The maintainer's words: "The steward gathers every open question for the member, across all PRs and repositories, into one view, so the member never hops between PRs" (answers in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).

## Why It Matters

Each pull request carries its own "Questions for the maintainer". With many requests in flight across repositories, a question in a pull request the member is not looking at waits unseen, and the work behind it waits too.

## Context to Resume

- Where it came from: the maintainer's answers in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, 2026-12-15.
- Needs stable question identifiers (`backlog:stable-question-ids-across-turns`), so a question keeps one identifier wherever it appears, and fits the member interface (`backlog:member-interface-for-efforts-and-messages`), whose slice not tied to a terminal session would show the view.
- **Defined target:** a steward command that lists, for one member, every open question across the group's repositories: its identifier, the pull request or request it belongs to, its context, options and recommendation, and whom it waits on; and a way to answer it there, the answer carried back to the session or pull request that asked. Questions come from pull request descriptions and from the request log's open questions (`guideline:reception-and-the-request-log` § The Request Log).
- **Known gap meanwhile:** the steward session gathers open questions by hand into its replies.
- **Open:** whether questions are read from pull request descriptions or recorded as request-log events when asked; how a question answered elsewhere is marked answered.

## Intended Shape

A question record or event with a stable identifier and state, a listing command across repositories, and the view in the member interface.
