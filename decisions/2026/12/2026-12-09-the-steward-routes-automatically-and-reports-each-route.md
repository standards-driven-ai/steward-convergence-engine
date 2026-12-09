---
decision_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91
decision_slug: 2026-12-09-the-steward-routes-automatically-and-reports-each-route
title: "The steward routes automatically from the first and reports each route so it can be corrected"
record_schema_version: 1
scope: repository
decided_on: 2026-12-09
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-09, stated_at: "2026-12-09T07:40:00Z"}
supersedes: [{record_kind: decision, record_uuid: 3ed2e137-d796-4ffe-ac6b-65b7203e211a, record_title: "The steward routes automatically; nobody carries work between sessions"}]
revises:
  - {record_kind: decision, record_uuid: 084cd483-12ee-4a30-a75a-f029fdc8ae5d, record_title: "Misroutes are recorded locally by default, and nothing is sent unless the group opts in", section: Consequences}
  - {record_kind: decision, record_uuid: db7b876a-1c84-4a06-a5e8-f419bf18d853, record_title: "Routing is checked against a corpus of expected routings and a second classifier, kept on evidence", section: Consequences}
related_records: [{record_kind: decision, record_uuid: 084cd483-12ee-4a30-a75a-f029fdc8ae5d, record_title: "Misroutes are recorded locally by default, and nothing is sent unless the group opts in"}]
---

# The steward routes automatically from the first and reports each route so it can be corrected

## Challenge Statement

`decision:2026-11-23-the-steward-routes-automatically` ended carrying work between sessions, but kept two gates while routing was unproven: the steward explained each route before starting the run and waited while the maintainer could approve, correct or intervene, and it was not to be released publicly until routing had proved reliable. Nothing said what "proved reliable" meant (`backlog/public-release-condition.md` held three unchosen options), so the release gate could hold the steward back indefinitely or be lifted by feel. The approval wait also put the maintainer's attention in front of every run, including the many routes that are plainly right, while a route that is wrong is just as visible, and just as correctable, if it is reported as the run starts.

## Decision

The steward routes automatically from the first, and nobody carries work between sessions. As it starts each run it reports how it routed the ask: which ask, which result kind, which engine, and why. It does not wait for approval; the member corrects a route that is off, and each correction is recorded as a misroute. It routes only to engines with a real manifest, brings an ask no engine produces to the member, and records every routing decision. Its release is not gated on routing having proved reliable.

The rules: `guideline:routing` § Routing Automatically.

## Rationale

Routing exists to remove the work of moving requests between sessions, so it should do that from the first run. What the earlier gates protected was the chance to catch a wrong route before it cost much. Reporting each route as the run starts keeps that chance: the member sees the ask, the kind, the engine and the reason at once, and can correct it while the run is young. The approval wait added nothing beyond that except a pause on every route, right or wrong.

Recording each correction as a misroute turns the member's corrections into the evidence routing is judged by, kept locally as `decision:2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent` rules. That evidence, the routing corpus and the second classifier are how routing quality is watched, continuously, rather than through a one-time bar before release whose measure was never settled.

Routing only to real manifests carries over from the superseded Decision, for the reason it gave: no provisional format has to be migrated later. An ask no engine produces now goes to the member who made it, not to the maintainer, since the member is the one who can supply the result, change the ask, defer it or bring an engine online, and so nothing is routed nowhere. Every routing decision is recorded so that routing quality is visible from the first request.

**When to revisit:** if misroutes caught only after a run has done costly work become frequent enough that a wait before running would have saved more than it costs.

## Options Considered

### Route automatically, report each route as the run starts, record corrections as misroutes (chosen)

The steward routes each ask as soon as it is classified and starts the run, telling the member at the same time which ask went to which engine as which result kind, and why. The member corrects a route that is off, and each correction is recorded as a misroute. Nothing gates release.

**Advantages**

- No carrying and no pause: every run starts as soon as the ask is routed.
- A wrong route is visible at once, with the reason the steward chose it, so the member can correct it early.
- Corrections become misroute records, the evidence routing is judged and improved by.
- No release gate whose measure is undefined.

**Disadvantages**

- A wrong route starts work before anyone has looked at it; the report limits, but does not remove, the work a misroute wastes.

### Explain each route and wait for approval until routing has proved reliable (the superseded rule)

The steward explains each route before starting its run and waits while the maintainer may approve, correct or intervene, and it is not released publicly until routing has proved reliable.

**Advantages**

- A wrong route can be stopped before any work starts.

**Disadvantages**

- Every route waits on the maintainer's attention, right or wrong.
- "Proved reliable" was never defined, so the wait had no stated end.

### Hold public release until a measurable bar is met

The steward routes as the chosen option does, but is not released publicly until a measured condition holds, such as a corpus pass rate or a misroute rate over a number of real asks.

**Advantages**

- An objective, repeatable condition for release.

**Disadvantages**

- The bar would rest on one person's corpus, and gathering enough real asks to meet it could hold the steward back for a long time; the same measures guard routing without gating release.

## Consequences

- `guideline:routing` § Routing Automatically states the report and the correction; the approval wait and the release gate are removed.
- `backlog/public-release-condition.md` is retired: there is no release condition left to define.
- The Consequences of `decision:2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent` and `decision:2026-11-23-routing-is-checked-against-a-corpus-and-a-second-classifier` that make their evidence the measure of a public release condition no longer hold: misroute records, the corpus and the second classifier watch routing quality continuously, and decide nothing about release.
- The routing tool (`steward-route`) records each routing decision, its reason and any correction in the request log, so the report and the misroute record come from the same events.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
