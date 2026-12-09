---
decision_uuid: 66edee94-431a-4011-ba71-66ab0be41915
decision_slug: 2026-11-25-stalls-are-repeats-without-progress-in-three-tiers
title: "A stall is a step repeating without progress or rounds that learn nothing, judged in three configurable tiers"
record_schema_version: 1
scope: repository
decided_on: 2026-11-25
concerns: [session-conduct, efficiency]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A stall is a step repeating without progress or rounds that learn nothing, judged in three configurable tiers

## Challenge Statement

Agents sometimes repeat a step without progress, or run rounds of a convergence loop that learn nothing. Left alone they spend a usage window circling; stopped too early they come back unresolved and cost the member a feedback cycle, when another round or two would have reached an answer that conforms to the standards.

## Decision

A stall is a step repeating without progress or rounds that learn nothing, judged against one of three configurable tiers, `standard` by default. A stall pauses the work and asks for help.

The rules: `guideline:queues-efforts-and-stalls` § Stalls; the tiers' values: `registry:stall-tiers`.

## Rationale

A stall rule has to balance two costs. Going nowhere should never mean circling forever; but if another round or two would reach a standards-conformant answer, it should run, because every feedback cycle with the member that is saved is a major gain in productivity. Counting repeats without progress separates circling from slow convergence: a step that keeps getting closer continues, a step that repeats with nothing changing stops. Rounds that teach something continue for the same reason; rounds that learn nothing are the signal to stop and ask.

The values were set low enough that a loop does not run on for long (thirty rounds of a naming loop is excessive, so the standard cap is 10) and high enough to give convergence a fair chance. Three tiers let a group trade patience against cost, and labelling the values as starting points keeps them open to change once saved runs show where they stop too early or too late. A fixed cap on rounds would be simpler, but it stops work that is converging and lets work that is circling run all the way to the cap.

**When to revisit:** once saved runs show the values stop too early or too late.

## Options Considered

### Repeats and empty rounds, in three tiers (chosen)

**Advantages**

- Stops circling without cutting off a loop that is still converging.
- Saves feedback cycles with the member by letting a near answer finish.
- Three tiers let a group trade patience against cost.

**Disadvantages**

- "Progress" and "nothing learned" must be judged each round.
- The values are guesses until tested against saved runs.

### A fixed cap on rounds

**Advantages**

- Simple to state and to check.

**Disadvantages**

- Stops converging work, costing a feedback cycle.
- Lets circling run all the way to the cap.

## Consequences

- An idea to test: agent claims or a closed-question check judging whether a round progressed. When a failed convergence reveals something missing from the agents' approach, the work is rerun to convergence and the gap is raised for the member to decide, so the process improves.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
