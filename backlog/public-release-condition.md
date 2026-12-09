---
backlog_item_uuid: 5d99f440-7097-4ec8-a0b6-922ca3a5309d
backlog_item_slug: public-release-condition
title: "What proves routing reliable enough for the steward's public release"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-11-27
discovered_by: "A steward engine session, 2026-11-27"
trigger: "Before the steward is released publicly"
concerns: [guardrails]
related_records:
  - {record_kind: decision, record_uuid: 3ed2e137-d796-4ffe-ac6b-65b7203e211a, record_title: "The steward routes automatically; nobody carries work between sessions"}
  - {record_kind: decision, record_uuid: 084cd483-12ee-4a30-a75a-f029fdc8ae5d, record_title: "Misroutes are recorded locally by default, and nothing is sent unless the group opts in"}
---

# What proves routing reliable enough for the steward's public release

## What

The maintainer ruled on 2026-11-23 that the steward is not released publicly until routing has proved reliable, but nothing says what "proved reliable" means. Three options follow; none is chosen, and option 1 is ruled out.

## Why It Matters

Without a stated condition, release is either held indefinitely or decided by feel, and nobody can tell how far routing is from the bar.

## Context to Resume

From `decision:2026-11-23-the-steward-routes-automatically`. Evidence available: the routing test corpus (the maintainer's past requests with expected handler kinds, kept in the maintainer's private workspace, never in this repository), the classifier comparison log, and local misroute records (`decision:2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent`).

### Option 1: release as a preview with explain-and-approve routing

Ruled out on 2026-11-29: once released, the steward doesn't wait for routing approval.

Release before reliability is measured, labelled a preview, with explain-and-approve on by default: the steward states how it will route each ask and the user approves or corrects before work starts.

- **Advantages:** releases soonest, alongside the engines; a wrong route costs one correction, not wasted work; real users' corrections become routing evidence (if they opt in to share).
- **Disadvantages:** reads as a departure from "not released until proved"; every ask costs the user an approval, which a user unused to the steward may find heavy; the steward's reputation is set by its weakest early routing.

### Option 2: a measurable bar

Release when the routing test corpus passes at a stated rate and the bounce rate over a stated number of real asks stays below a stated threshold; the maintainer sets the numbers.

- **Advantages:** objective and repeatable; shows progress toward release; the same measure keeps guarding routing after release.
- **Disadvantages:** the bar is only as good as the corpus, which comes from one person's requests and may not represent other groups; time to gather enough real asks may push release past the launch date; choosing numbers needs care to avoid a bar that is met but meaningless.

### Option 3: stretch

Hold the steward back from the launch set and release it later, when routing has proved reliable by whatever measure, while the engines release without it.

- **Advantages:** honours the ruling literally; the engines, which work without a steward, are not held back.
- **Disadvantages:** the launch lacks the coordination that makes several engines work as one; users meet the engines in their weaker, stand-alone form first; the release date of the steward stays open.

The options can combine, for example a preview (1) that drops its label when a bar (2) is met.

## Intended Shape

A Decision that states the release condition, and, if it is measurable, a task that reports progress against it.
