---
decision_uuid: a52dbe70-eedd-4f4a-ba6f-64eef0f89bba
decision_slug: 2026-12-03-installing-engines-never-leaves-one-unusable
title: "Installing engines never leaves one unusable, and standards come as defaults or a guided selection"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [change-control, standards-packages]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Installing engines never leaves one unusable, and standards come as defaults or a guided selection

## Challenge Statement

A steward downloads engines for a group. An engine without the standards it needs cannot work, and the steward has no expertise in each discipline to choose them. Some disciplines, such as software design, need a process of their own to decide what a group needs, such as a technology stack.

## Decision

A download never leaves an engine unusable. Where the group has supplied no standards, the steward offers defaults or a guided selection, engines may help during and after initialization, and the standards that help select standards are replaceable.

The rules: `guideline:initialization-and-installs` § Installing Engines and Standards.

## Rationale

Two facts shape this: a download must never leave an engine unusable, and the steward does not have per-discipline expertise. A working default makes an engine usable at once, and guided selection, starting from a recommendation when the interview already supports one, lets a group shape it without knowing every standard. Because the steward lacks each discipline's knowledge, it may talk with engines during initialization, and an engine that later meets a need its standards do not cover fetches more itself. Having the steward choose every standard would put one place in charge but would demand every discipline's expertise of it. Keeping the selection standards replaceable lets a group bring a private or unofficial alternative at any time.

**When to revisit:** when the standards-selection consideration's Decisions in the kernel and the standards repository are recorded; this Decision covers only the steward's part.

## Options Considered

### Defaults or guided selection, with engines taking part (chosen)

**Advantages**

- Every engine works from install.
- Choices come from the engine that knows the discipline.
- A recommendation spares a group questions the interview already answered.
- Selection standards stay replaceable.

**Disadvantages**

- The steward and engines must talk during initialization.

### The steward chooses every standard

**Advantages**

- One place decides.

**Disadvantages**

- The steward would need every discipline's expertise.
- A discipline's own selection process, such as choosing a stack, would be bypassed.

## Consequences

- How standards are found (individually, in recommended bundles, from official lists) and pinned per project is ruled outside the steward.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
