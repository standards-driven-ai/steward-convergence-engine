---
backlog_item_uuid: 6e974a21-be14-4615-a68a-c43a5bab2f95
backlog_item_slug: direct-dialogue-with-a-steward-managed-engine
title: "A direct dialogue between a member and a steward-managed engine, for back-and-forth work"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-12-15
discovered_by: "The maintainer's answers in steward request 01a27cc1-6a21-72aa-b14b-cdf3a0253245, 2026-12-15"
trigger: "When a member iterates with one engine over several turns, such as on a plan, and relaying through the steward costs more than it carries"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: a47a0798-1299-4795-9e53-03f69b431de2, record_title: "Engines coordinate only through the steward, and read one another's context through the context tool"}
  - {record_kind: decision, record_uuid: 05c2460e-4199-4a6b-a5e1-b1355438fe2c, record_title: "The steward and an engine exchange messages through a message queue; neither reads the other's transcript"}
---

# A direct dialogue between a member and a steward-managed engine, for back-and-forth work

## What

A direct dialogue between a member and an engine the steward manages, for work that needs a back-and-forth, such as iterating on a plan. The maintainer's words: "A direct dialogue with a steward-managed engine, to save tokens when a back and forth is needed, such as iterating on a plan" (answers in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).

## Why It Matters

Today the steward routes the ask to the engine, and the engine's proposal comes back through the steward (`guideline:messages-between-steward-and-engines`). Each turn of an iteration crosses the steward twice, costing its tokens and a relay's delay, while the steward adds nothing to a turn that only refines the proposal.

## Context to Resume

- Where it came from: the maintainer's answers in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, 2026-12-15.
- Constraints: engines coordinate only through the steward (`decision:2026-11-27-engines-coordinate-only-through-the-steward`), and the steward and an engine exchange messages through the queue, neither reading the other's transcript (`decision:2026-12-03-messages-pass-through-a-message-queue`). A direct dialogue is between the member and one engine, not between engines, but it still bypasses the steward's tracking.
- **Defined target:** the steward opens the dialogue (the member asks for it, or the steward proposes it when an ask needs iteration), records that it is open in the request log, and steps out; the member and the engine session talk directly, the engine's session as `guideline:engine-sessions` runs it; when the iteration ends, the engine reports the outcome to the steward through the queue, which records it against the ask and resumes routing.
- **Known gap meanwhile:** every turn relays through the steward; a member can attach to the engine's session (`task route -- sessions`), but nothing records what was agreed there.
- **Open:** whether the dialogue's turns, or only its outcome, are recorded; how the steward knows the dialogue ended; whether the engine's proposal needs the steward's check before it is acted on.

## Intended Shape

An event kind for a dialogue opened and closed, a steward command that opens one and hands the member the way in, and the engine's closing report through the existing queue.
