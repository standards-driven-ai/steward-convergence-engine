---
decision_uuid: 0b7cd3a2-ca59-4b76-b690-07fcf7348991
decision_slug: 2026-11-24-the-steward-commits-operational-records
title: "The steward commits its operational records directly"
record_schema_version: 1
scope: repository
decided_on: 2026-11-24
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward commits its operational records directly

## Challenge Statement

The steward keeps operational records as it works: messages, asks, signals, runs, routing decisions and evidence. They change many times a request. Sending each through a pull request would make a person review bookkeeping and would stall routing behind reviews. The steward plan had left open whether the steward commits them directly.

## Decision

The steward commits its operational records directly, without a pull request; standards, settings and Decisions still go through pull requests.

The rules: `guideline:merging-and-changes` § What the Steward Commits Directly.

## Rationale

Review is for what decides something; operational records only state what happened. A review of them adds no judgment, so sending them through pull requests would spend a person's attention on bookkeeping and hold routing behind every merge. Committing them directly keeps routing moving and still leaves a full history in git, where a mistake can be found and corrected after the fact. Standards, settings and Decisions do decide things, so they keep the pull request.

The steward is an engine. That is why it needs no special rules of its own beyond this one about its records: in everything else it follows the kernel's rules for engines.

**When to revisit:** if a record the steward commits directly turns out to carry a ruling or a setting.

## Options Considered

### Operational records committed directly (chosen)

**Advantages**

- No review of bookkeeping, which carries no judgment to review.
- Routing never waits on a merge.
- Git still holds the full history of every record.

**Disadvantages**

- Mistakes in operational records are caught after the fact.

### Every record through a pull request

**Advantages**

- One path for every change; every record is seen before it lands.

**Disadvantages**

- A person reviews bookkeeping many times a request.
- Routing stalls behind each review.

## Consequences

- The steward plan's open question on operational records is closed by this Decision.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
