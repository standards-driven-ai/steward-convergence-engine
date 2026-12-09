---
decision_uuid: 61c97c46-76b5-4c00-aa67-df6a15645cce
decision_slug: 2026-11-25-work-is-queued-by-priority-within-usage-windows
title: "Work is queued by priority within usage windows, with a cut line the requester can see"
record_schema_version: 1
scope: repository
decided_on: 2026-11-25
concerns: [efficiency]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Work is queued by priority within usage windows, with a cut line the requester can see

## Challenge Statement

A group's agents run on subscription windows (five-hour and weekly) and sometimes paid credits. Work arrives faster than a window allows, items differ widely in size, and a requester who expects a result in minutes may find it waiting. A cap on the number of runs, the first proposal, protects nothing when one heavy run can exhaust a window by itself.

## Decision

Work is queued by priority within usage windows, in any number of parallel queues, with usage estimates and a cut line the requester can see; window reserves, size-class behaviour and paid spill-over are settings, and a permission holder marks items urgent.

The rules: `guideline:queues-efforts-and-stalls` § Queues and Usage Windows.

## Rationale

Usage, not run count, is what a window spends, so the steward reasons about usage. Runs come in very different shapes and sizes: one heavy run can burn through a five-hour window on its own, and a fleet of the most capable model's agents has used a five-hour window quickly and much of a weekly window in a day. A run cap would hold back many light runs for nothing and still let a heavy one through. Estimating each item, tracking what it actually uses, and drawing a cut line is better than guessing with run counts, and a visible cut line lets a member decide what matters most and slot items in.

Telling a requester when work queues keeps them from expecting a result in minutes only to learn later that it never started. Anyone with the permission may mark an item urgent, not only one person, because urgency is a group's call. The settings carry everything a group may reasonably choose differently: one member wants work started to be done fully, with no run budgets, no size-class stops and paid credits off, and another may want reserves and limits. A model meant for a purpose is waited for rather than swapped, and using the most capable model on mechanical work is a sign of an optimization to make, not a reason to keep it busy.

**When to revisit:** if usage estimates prove too poor to draw a useful cut line.

## Options Considered

### Usage estimates, a cut line and configurable windows (chosen)

**Advantages**

- Matches how windows are actually spent, whatever the size of each run.
- The member sees the cut line and steers the order.
- Requesters know when work is queued rather than waiting on it.
- Each group sets reserves, budgets and credits to its own preference.

**Disadvantages**

- Needs estimates per item and tracking of actual usage.

### A cap on the number of runs

**Advantages**

- Simple to count.

**Disadvantages**

- One heavy run can still exhaust a window.
- Many light runs are held back for nothing.
- Says nothing about what is in flight and what waits.

## Consequences

- The steward needs a usage estimate per item and a record of actual usage, which the cost tool supplies.
- Sub-agent limits may be offered as a setting; none is configured for the maintainer.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
