---
backlog_item_uuid: fbf9a884-f10c-4a31-972e-b9f5bd1be86a
backlog_item_slug: request-context-across-engines
title: "What later engines in a chain learn of a request, and intake questions per engine"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-11-28
discovered_by: "A steward engine session, 2026-11-28"
trigger: "A request is first routed through a chain of two or more engines"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 29e6f2db-33d9-4508-9e56-23e8c99d4ec2, record_title: "Asks are separated from a conversation and routed one by one"}
---

# What later engines in a chain learn of a request, and intake questions per engine

## What

Two open questions about requests that pass through several engines:

1. **What later engines see.** Whether an engine called later in a chain sees the original request. The maintainer leans toward the upstream engine capturing and passing on the helpful context, including context a use case does not strictly define, rather than every later engine reading the raw request.
2. **Intake questions per engine.** Knowing which intake questions belong to which engine or engines, and which to all. Where engines would answer the same general question differently, because of their focus and context, the answers are tracked separately.

## Why It Matters

Later engines need enough context to act on intent without each rereading everything, and a member should never be asked the same question twice or have one engine's answer stand in for another's.

## Context to Resume

- The maintainer, 2026-11-29T03:00:44Z, on the steward PR: it "might be beneficial for the request to be available to engines called later but maybe not"; it may be better "to have a way for the product engine to capture and provide that other helpful context".
- 2026-11-30T00:51:52Z, approving the steward-to-engine request proposal: "I think it'd do well to be able to know which intake questions belong to which engine(s) and which belong to all"; the maintainer noted an engine confirms rather than asks again, so the idea may be additive.
- The request and its intent travel together: `decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed`. The steward plan's open question 4 holds the first point.
