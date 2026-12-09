---
decision_uuid: c1ba09d4-a998-4924-b1e3-04196f434075
decision_slug: 2026-12-09-sharing-an-asks-restatement-is-an-option-that-never-holds-routing
title: "Sharing an ask's restatement with the member is an option, off by default, and never holds routing"
record_schema_version: 1
scope: repository
decided_on: 2026-12-09
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-09, stated_at: "2026-12-09T09:00:00Z"}
revises:
  - {record_kind: decision, record_uuid: 29e6f2db-33d9-4508-9e56-23e8c99d4ec2, record_title: "Asks are separated from a conversation and routed one by one", section: Decision}
  - {record_kind: decision, record_uuid: c0ecb34b-6868-4b31-9568-d222950789b4, record_title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces", section: Consequences}
related_records: [{record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}]
---

# Sharing an ask's restatement with the member is an option, off by default, and never holds routing

## Challenge Statement

`decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed` made stating each ask back to the requester an option set at initialization, and `registry:steward-configuration-options` gave it as `restate_requests`: on by default, with work waiting until the member confirmed the restatement. `decision:2026-12-09-the-steward-routes-automatically-and-reports-each-route` then ruled that routing never waits for approval: the steward routes, reports each route as the run starts, and the member corrects a route that is off. An option whose default holds every ask until the member confirms it puts back the wait that Decision removed.

## Decision

The steward always restates each ask as intent, routes it, and reports how it routed it; that is unchanged. Sharing the restatement with the member is an option, `set_at_initialization.share_restated_asks`, off by default. When it is on, the steward shares each ask's restatement with the member as it routes the ask. Sharing never holds routing: the steward does not wait for the member's confirmation, and the member intervenes if something goes awry. A confirmation the member gives is recorded with the routing decision.

The rules: `guideline:routing` § Asks; the option: `registry:steward-configuration-options`.

## Rationale

The steward restates every ask for its own work: the restated intent is what it classifies and what travels with the request to the engine. Whether the member also sees that restatement is a preference about how much the member reads, so it belongs with the other review preferences a member sets at initialization. A member who wants to check the steward's reading can have it shared; one who does not is spared it, since the route report already says what the steward understood the ask to be and where it sent it.

The wait is what this Decision removes. A route that is wrong is visible in the report as the run starts and correctable then, as `decision:2026-12-09-the-steward-routes-automatically-and-reports-each-route` rules; holding every ask for a confirmation would charge the member's attention on every ask to catch the few that a correction catches anyway. So sharing, when on, informs rather than gates, and the default is off: route and report.

**When to revisit:** if misunderstandings that a confirmation would have caught keep reaching runs and costing more than the wait would.

## Options Considered

### An option, off by default, that never holds routing (chosen)

The member chooses at initialization whether the steward shares each ask's restatement with them, in their own words, as it routes the ask. It is off unless they turn it on. Shared or not, the steward routes without waiting for a reply, and records a confirmation when one is given.

**Advantages**

- Routing never waits; the route report and the member's correction keep a wrong reading from running long unseen.
- A member who wants to see each restatement can have it, without making others read it.

**Disadvantages**

- A misreading of the ask is caught only after its run has started.

### An option, on by default, that holds work until the member confirms (the revised rule)

The steward states each ask back to the member and waits for the member to confirm the restatement before routing it, unless the member turns the option off.

**Advantages**

- A misreading is caught before any work starts.

**Disadvantages**

- Every ask waits on the member's attention, which the route-and-report rule removed.

## Consequences

- `registry:steward-configuration-options` lists `set_at_initialization.share_restated_asks` (default `false`) in place of `restate_requests`; initialization asks it among the first tier.
- `steward-route record` records a routing decision without a confirmation, and records the member's confirmation when one was given.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
