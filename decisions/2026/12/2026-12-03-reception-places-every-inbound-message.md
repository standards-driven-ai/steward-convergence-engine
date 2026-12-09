---
decision_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f
decision_slug: 2026-12-03-reception-places-every-inbound-message
title: "Reception places every inbound message in a request before any session works on it"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Reception places every inbound message in a request before any session works on it

## Challenge Statement

`decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed` rules that a request is an open conversation and that related requests arrive before others finish. A message sent later may belong to an earlier request, and through a spoken or chat channel it does not arrive already sorted. Messages sent at different times may belong to one request, and a follow-up sent before the first is processed must not land in a new session with no context. This cannot wait for later, because it decides where every message goes from the first. The step that decides it needs a name distinct from an engine's own intake step, needs guardrails stronger than one model's guess, and will be iterated as matching improves, including checks that answer in under a second.

## Decision

Reception places every inbound message in a new or active request before any session works on it, settling it by a request for information, a confirmed binding, or association by closed questions. It decides alone only in the clear cases, asks the member otherwise, never authorizes, amends or drops, and announces every placement so it can be undone.

The rules: `guideline:reception-and-the-request-log` § Reception.

## Rationale

A message in the wrong place does more harm than a question: a wrong addition amends work in flight, and a wrong new request splits one matter across two engine sessions. So reception decides alone only where the evidence is strong, and otherwise asks the member, in the member's own terms. Placing every message before any session works on it is what guarantees a follow-up always reaches its request's context, without the member choosing sessions.

In a trial on 2026-12-03 of 60 synthetic messages against five active requests, two classifiers agreed on all 40 clear cases; placing by binding alone caused the most wrong additions, four from 14 threaded messages whose subject had drifted; and requiring both classifiers to agree, asking otherwise, left two wrong additions and 18 questions. So a binding is evidence and not proof, and disagreement is the signal to ask.

The step is named "reception" rather than triage, which suggests ranking, or dispatch or front door, and the name keeps it apart from an engine's own intake step.

**When to revisit:** after the trial is repeated on real requests; when a closed-question service answers in under a second.

## Options Considered

### Reception in front of every request, placing before any session works (chosen)

**Advantages**

- The member never chooses a session; a follow-up always reaches its request's context.
- Wrong additions are kept low by asking when the classifiers disagree or a binding is not confirmed.
- Every placement is announced and can be undone, and a corrected placement becomes evidence for improving the matching.

**Disadvantages**

- A step, and sometimes a question, before work starts.
- Closed-question checks add time until a service answers in under a second.

### The member picks the session

**Advantages**

- Nothing to build; the member knows best where a message belongs.

**Disadvantages**

- The member carries work between sessions, against `decision:2026-11-23-the-steward-routes-automatically`.
- The member must know which sessions exist and what each holds.

### Place by best guess, never ask

**Advantages**

- No questions; work starts at once.

**Disadvantages**

- A wrong addition amends work in flight.
- A wrong new request splits one matter across two engine sessions.
- In the trial, placing by binding alone caused the most wrong additions.

## Consequences

- The log carries, per request, a one-line intent summary, participants, bindings and open questions (`decision:2026-12-03-the-request-log-is-a-record-of-events`).
- The association question joins the routing test corpus and the classifier comparison.
- "Reception" is this step's name; an engine's intake step keeps its own.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
