---
decision_uuid: 0988de1e-4749-4114-9606-7d5e79c12124
decision_slug: 2026-12-09-every-ask-is-stated-back-and-confirmed-before-routing
title: "Every ask is stated back to the requester and confirmed before it is routed"
record_schema_version: 1
scope: repository
decided_on: 2026-12-09
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-09, stated_at: "2026-12-09T07:40:00Z"}
revises:
  - {record_kind: decision, record_uuid: 29e6f2db-33d9-4508-9e56-23e8c99d4ec2, record_title: "Asks are separated from a conversation and routed one by one", section: Decision}
  - {record_kind: decision, record_uuid: c0ecb34b-6868-4b31-9568-d222950789b4, record_title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces", section: Consequences}
---

# Every ask is stated back to the requester and confirmed before it is routed

## Challenge Statement

`decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed` made restating each ask as intent mandatory, but left stating it back to the requester as an option set at initialization, and `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` listed that option among the first-tier questions (`restate_requests` in `registry:steward-configuration-options`). With the option off, the steward classifies and routes its own reading of the request, and nobody checks that reading against what the requester meant before an engine starts work on it. Intake depends on that check: a restatement nobody confirmed carries a misunderstanding straight into the run, where it is found late and costs a run to undo.

## Decision

Stating each ask back to the requester, in the requester's own words with no identifier or list term the requester did not use, and waiting for the requester to confirm it, is always part of intake. It is not configurable: no group, member or initialization answer turns it off. An ask is routed only once the requester has confirmed it.

The rules: `guideline:routing` § Asks; initialization's first tier no longer asks about it (`guideline:initialization-and-installs` § Bringing a Steward Online), and `restate_requests` is removed from `registry:steward-configuration-options`.

## Rationale

Restating an ask as intent is the steward's reading of what was asked; only the requester can say whether the reading is right. Confirming it before routing is what makes the classification, the route and the run rest on what the requester meant rather than on one model's interpretation. Without it, the failures intake exists to prevent pass through unchecked: a narrowed or widened scope, a proposed solution taken as the need, an ask merged with another. Those surface only when a result comes back wrong, after a run has been spent.

An option to switch the check off invites exactly that failure for the sake of a moment saved per ask, and a group that turned it off would meet broken results without knowing why. The cost of the check is one short exchange per ask, in the requester's own words, which is small beside a misdirected run.

An engine's signalled need is still not stated back to a person: the engine framed and checked it before sending (`guideline:messages-between-steward-and-engines` § The Message Queue), and it is not a member's request.

**When to revisit:** if a channel arises where the requester cannot be asked to confirm before work starts, such as an unattended trigger, which would need its own ruling rather than an opt-out.

## Options Considered

### Always state each ask back and wait for confirmation (chosen)

**Advantages**

- Every route and run rests on a reading the requester has confirmed.
- A misunderstanding is caught before any work starts, at the cost of one exchange.
- One behaviour for every group; nothing to configure or explain at initialization.

**Disadvantages**

- Each ask waits for the requester's confirmation before it is routed.

### A first-tier option, on by default (the revised rule)

**Advantages**

- A group that wants fewer exchanges can switch them off.

**Disadvantages**

- With it off, intake has no check that the restatement matches what was meant, and things break without it.
- One more question at initialization, for a setting that should not be changed.

## Consequences

- `guideline:routing` § Asks states the check as mandatory; `guideline:reception-and-the-request-log` § Reception no longer calls repeating a request back a group's option.
- `restate_requests` is removed from `registry:steward-configuration-options` and from the steward's configuration reader; a `group-configuration.yaml` that still sets it is refused as naming an unknown option.
- The routing tool (`steward-route record`) refuses to record a routing decision without the requester's confirmation of the restated ask.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
