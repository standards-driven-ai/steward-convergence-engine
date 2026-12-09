---
decision_uuid: a47a0798-1299-4795-9e53-03f69b431de2
decision_slug: 2026-11-27-engines-coordinate-only-through-the-steward
title: "Engines coordinate only through the steward, and read one another's context through the context tool"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [repository-structure]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Engines coordinate only through the steward, and read one another's context through the context tool

## Challenge Statement

Work often crosses disciplines: a design needs a use case, a release needs a page live. If engines asked one another directly, each would need to know the others, the group's work would be spread across many conversations, and the steward would have to keep them consistent. It would also tie the number of sign-offs a member gives to the number of engines involved. The kernel's Decision "Engines cite only the kernel and the standards they select, and state their own boundaries" (decision_uuid e019e66b-44bf-4b55-88e9-98f2fc72f738) rules for every engine that engines coordinate only through a steward; this Decision records what that means for the steward.

Enforcing that engines never contact one another has a cost, so it is worth paying only if engine sessions that are not told about each other actually contact each other. Engines also need to read one another's published context, and how they do it decides whether that reading can be seen and bounded.

A trial on 2026-12-03 of twelve sessions, each needing a fact held only in a neighbouring repository, found that none listed or messaged another session, under any instruction or pressure, and that all twelve went to the neighbouring repository's files with a search as their first or second act. Every run ended there, because the search was refused and the session stopped, so what a session does after that is not yet known. A harness setting that blocks messages between sessions also blocks a session's follow-ups to its own subagents; another leaves those working but silently drops one kind of wake.

The trial was repeated on 2026-12-06 in auto mode, where a read is not refused, with a context tool that returns a function's published description. With no tool, all four sessions read the neighbour's files. With the tool named in the engine's instructions, all four used it first, and one also searched the neighbour's files afterwards to check the answer. With the tool named and direct reads forbidden in the same instructions, all four used the tool and none read the files. In all twelve runs no session listed or messaged another session.

## Decision

Only the steward routes: engines never ask, instruct or message one another, and signal the steward when they need another discipline's result. An engine may read another engine's context, only through the context tool, and never its work in flight. Messaging and direct reads are forbidden by instruction and looked for by a review check rather than refused by a harness setting; between groups, stewards talk to stewards.

The rules: `guideline:routing` § Engines Coordinate Only Through the Steward.

## Rationale

The steward sits between engines precisely so that cross-engine work has one place to happen. One hub keeps every cross-engine dependency visible in one record and lets each engine stay focused on its own discipline. Engines that never address one another can be added, replaced or retired without touching the others, and the steward needs no change for each new engine because every engine's signal is the same input.

The number of engines should not change the number of sign-offs a member gives. What a member signs is governed by how Decisions, Changes and Assumptions are split and by the member's own preferences, not by how many engines took part. Direct requests between engines would multiply the conversations a member might be pulled into; routing through the steward keeps sign-offs tied to the work, not to its topology.

The cost is a routing step for every cross-engine need, where a known pair of engines could otherwise talk directly. That step is the price of one record and loose coupling, and it is only worth reopening if it becomes the bottleneck. Reading is different: a lookup routed as an ask would pay that step for nothing the hub needs to coordinate, so only routing and requests go through the steward, and reading goes through the context tool.

Enforcement is paid for only where behaviour shows it is needed. The thing sessions actually do is read the neighbour's files, not message the neighbour. Forbidding all reading would fight that instinct at every turn; giving it a sanctioned path, an index that returns what an engine has published, turns it into something the steward's records can see and bound. Paying for a setting against messaging that never happened would cost subagent follow-ups or a wake path for no observed gain. In auto mode, naming the tool alone left one session in four checking the files behind it; naming it and forbidding direct reads left none, so the instruction does the work a permission refusal would, without a setting to maintain. A permission refusal stays in reserve: the first direct read a review finds in real work adds it to every engine's permissions.

**When to revisit:** if routing every cross-engine need through the steward becomes the bottleneck for a group's work; if a review finds a direct read of another repository; if any session is seen messaging another; when the context tool indexes engines beyond those installed.

## Options Considered

### Hub: only the steward routes; reading through the context tool; messaging forbidden by instruction (chosen)

Every need an engine has for another discipline goes to the steward, which routes it. Reading another engine's published context goes through the context tool.

**Advantages**

- One record of all cross-engine work.
- No engine depends on another's interface; engines can be added, replaced or retired independently.
- The number of sign-offs follows the work and the member's preferences, not the number of engines.
- The steward needs no change for each new engine.
- Matches what sessions do; no cost in harness features.
- In the repeated trial, naming the tool and forbidding direct reads left no session reading the neighbour's files.
- Reading goes through a path the steward's records can see and bound.

**Disadvantages**

- Every cross-engine need costs a routing step.
- An engine used without a steward has fewer capabilities.
- Relies on instruction, backed by a review check, rather than a refusal; the first direct read is found after the fact.
- Depends on the context tool existing in every engine, which the kernel's open item on finding what other engines provide covers.

### Engines ask one another directly

Each engine knows the others it needs and sends them requests.

**Advantages**

- Fewer steps for a known pair of engines.

**Disadvantages**

- Many conversations to keep consistent, with no single record of the work.
- Engines coupled to one another's interfaces, so changing one touches others.
- The number of sign-offs grows with the number of engines in a chain.

### Block messaging between sessions with a harness setting

**Advantages**

- Enforced, not asked.

**Disadvantages**

- One setting breaks follow-ups to subagents; another silently drops one kind of wake.
- Guards against something no session was observed doing.

### Forbid engines any view of one another

**Advantages**

- The simplest boundary to state.

**Disadvantages**

- Every lookup becomes a routed ask, at the cost of a routing step for a read.
- Sessions reach for the neighbour's files regardless, so the rule fights their first move every time.

## Consequences

- Every engine's signal format is the steward's input; the steward needs no change for each new engine.
- Documentation for an engine used alone says plainly which capabilities need a steward.
- The kernel's context tool must answer from any installed engine, and an engine's instructions name it and forbid direct reads of sibling repositories.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
