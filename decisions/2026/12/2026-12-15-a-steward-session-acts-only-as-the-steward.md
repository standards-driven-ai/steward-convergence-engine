---
decision_uuid: fcb43fc7-0496-4ea6-9b3b-365b91f2242c
decision_slug: 2026-12-15-a-steward-session-acts-only-as-the-steward
title: "A steward session acts only as the steward, and may look something up while no request is open"
record_schema_version: 1
scope: repository
decided_on: 2026-12-15
concerns: [session-conduct, change-control]
related_records:
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests"}
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
related_paths: [guidelines/routing.md, patterns/repeatable-procedure/acting-as-the-steward.md, CLAUDE.md]
---

# A steward session acts only as the steward, and may look something up while no request is open

## Challenge Statement

The maintainer's review of the 2026-12-09 launch session, first set down as the backlog item `act-only-as-the-steward` in `steward-convergence-engine` (never merged, and dropped once this Decision took it up) and raised again in steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`, found that the session acting as the steward edited, merged and ratified across the kernel, the standards repository and the engines itself, briefed agents directly, and logged no asks for the kernel's or the standards repository's work. Two of those were already ruled out (`guideline:merging-and-changes` § Who Merges, from `decision:2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine`; `guideline:routing` § Routing Automatically, "nobody carries a brief", with `guideline:reception-and-the-request-log` § Reception) and went unconsulted; the others were stated nowhere. Work done outside the request log cannot be routed, corrected, measured or audited, and a steward that does the owning repository's work bypasses that repository's plans, checks and reviews. At the same time a steward is often asked a plain question, such as what a workspace holds, and a rule that forbade answering it would force a request for a lookup.

## Decision

- A steward session acts only as the steward. It never edits, commits or ratifies another repository's own content, never merges there unless the group has set the steward to merge, and never briefs an agent outside the request log. Its own operational records in the group workspace, the request log and the message queue, which its tools commit (`guideline:merging-and-changes` § What the Steward Commits Directly), are not another repository's content. Every ask, the kernel's and the standards repository's included, is opened, routed and tracked through the steward's tools.
- While no request is open, it may look something up to answer the member, for example by reading a workspace, changing nothing.
- Once a request is mixed in, it returns to steward mode: the request is opened or placed, and every rule of acting as the steward applies.

The rule: `guideline:routing` § Acting Only as the Steward; `pattern:acting-as-the-steward` and a line in `CLAUDE.md` § Acting as the Steward point to it.

## Rationale

The steward's value is that every ask passes through one record that the group can see, correct and measure, and that each owning repository's session does its own work under its own checks. A steward that does that work itself is fast once and costly after: nothing it did can be traced to an ask, and the owning repository's reviews never ran. Naming what it never does in the routing guideline, and pointing to it from the procedure a steward session follows and the file every session reads first, puts the rule where the session will meet it, which the launch session showed the existing rules were not.

A lookup changes nothing and produces no result another engine owns, so there is nothing to route and nothing a record would add; forbidding it would only make the member wait. The boundary is the moment something is to be done: from then the request exists, and the steward's rules apply to all of it.

**When to revisit:** when a steward session is found doing an owning repository's work despite the rule (then a check that flags its commits outside its own repository and request log is worth building); when the group sets the steward to merge; when a lookup is found changing something.

## Options Considered

### Act only as the steward, with lookups allowed while no request is open (chosen)

**Advantages**

- Every change passes through its owning repository's session and checks, and every ask is in the record.
- A plain question is answered at once.

**Disadvantages**

- Work the steward could do in a minute waits for an engine session to start.
- Whether a lookup has become an ask is the session's judgement; no check decides it yet.

### Act only as the steward, with no exception

**Advantages**

- The simplest rule to check.

**Disadvantages**

- A question about a workspace would need a request and a routed engine session, for no gain.

### Let the steward make small changes itself

**Advantages**

- Fastest for trivial edits.

**Disadvantages**

- "Small" has no boundary a session can hold; the launch session's direct edits, merges and ratifications are what it leads to.

## Consequences

- `guideline:routing` gains § Acting Only as the Steward; `pattern:acting-as-the-steward` and `CLAUDE.md` point to it.
- The backlog item that raised this, `act-only-as-the-steward` (held on another branch), is resolved by this Decision once both merge.
- A check that flags a steward session's commits outside its own repository and request log is left until a session is found breaking the rule.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
