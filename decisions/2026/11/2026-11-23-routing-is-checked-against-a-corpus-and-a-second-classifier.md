---
decision_uuid: db7b876a-1c84-4a06-a5e8-f419bf18d853
decision_slug: 2026-11-23-routing-is-checked-against-a-corpus-and-a-second-classifier
title: "Routing is checked against a corpus of expected routings and a second classifier, kept on evidence"
record_schema_version: 1
scope: repository
decided_on: 2026-11-23
concerns: [guardrails]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Routing is checked against a corpus of expected routings and a second classifier, kept on evidence

## Challenge Statement

`decision:2026-11-23-the-steward-routes-automatically` routes every ask without a person carrying it. Routing must prove reliable before public release, and a single classifier gives no signal when it is wrong. Classification also has a cost on every ask, so a cheaper classifier that is just as good would matter.

## Decision

Routing is checked against a private corpus of expected routings, run selectively when routing changes, and each ask is classified a second time by a closed-question service kept only if it helps. Disagreement leads to clarifying questions.

The rules: `guideline:routing` § Checking Routing.

## Rationale

Reliability has to be shown, not assumed, and every check is kept or dropped on evidence. A corpus with expected answers turns "routing is reliable" into something a program can check, and running only the cases a change touches keeps that check cheap. Two classifiers that disagree mark the asks most likely to be misrouted, which is where a question to the requester costs least.

Running the second classifier side by side, and logging both, is insightful either way: if it catches misroutes the first misses, it stays; if it does not, it goes. If the closed-question service turns out to handle every case, it is far quicker than a model and cheaper, which would be a meaningful performance gain. Against a single classifier corrected by people, this costs a second classification per ask and corpus upkeep, and gains errors caught before work starts rather than after it goes to the wrong engine.

**When to revisit:** once the log shows whether the second classifier catches misroutes the first misses.

## Options Considered

### Corpus and a logged second classifier (chosen)

**Advantages**

- Routing quality is measured, not assumed.
- Disagreements are caught, and asked about, before work starts.
- The log shows whether the second classifier helps, so it is kept or dropped on evidence.
- If the closed-question service handles every case, routing becomes faster and cheaper.

**Disadvantages**

- A second classification per ask.
- The corpus needs upkeep as engines and result kinds change.

### One classifier, corrected by people

**Advantages**

- Cheapest per ask.

**Disadvantages**

- Errors surface only after work goes to the wrong engine.
- Nothing shows how reliable routing is before public release.

## Consequences

- Workspace content goes to the closed-question service only where the workspace permits, and text with a personal detail is kept out.
- The corpus's results decide when the public release condition is met (`backlog/public-release-condition.md`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
