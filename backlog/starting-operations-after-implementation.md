---
backlog_item_uuid: 8e5e1bcc-a96a-4e34-9c49-fca33d73875a
backlog_item_slug: starting-operations-after-implementation
title: "The steward starts software operations after implementation completes"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-11-28
discovered_by: "A steward engine session, 2026-11-28"
trigger: "A software-operations engine exists"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: 3ed2e137-d796-4ffe-ac6b-65b7203e211a, record_title: "The steward routes automatically; nobody carries work between sessions"}
---

# The steward starts software operations after implementation completes

## What

In some cases the steward starts software operations, but only after software implementation completes. A software-operations engine may also listen for signals, such as CI/CD progress or completion, before it acts.

## Why It Matters

Deployment and other operational work depends on finished implementation; starting it early, or without the signals it needs, would act on incomplete work.

## Context to Resume

- The maintainer, 2026-11-29T03:00:44Z.
- Software Implementation's result kinds may include signals to an operations engine (same message).
- No software-operations engine exists yet.
