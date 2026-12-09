---
decision_uuid: 3ed2e137-d796-4ffe-ac6b-65b7203e211a
decision_slug: 2026-11-23-the-steward-routes-automatically
title: "The steward routes automatically; nobody carries work between sessions"
record_schema_version: 1
scope: repository
decided_on: 2026-11-23
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward routes automatically; nobody carries work between sessions

## Challenge Statement

The steward's first plan had the steward write a brief and a person open the target session and paste the brief's path, automating delivery only after routing had proved reliable by hand. Carrying briefs between sessions is tedious and error-prone, and every carried brief is a chance to drop or alter what was asked. A steward that cannot deliver its own routing leaves the person who carries it paying that cost on every request, and once the steward is released to the public, nobody using it should be expected to carry anything.

## Decision

The steward routes automatically from its first version, so nobody carries work between sessions. It explains each route before running until routing has proved reliable, routes only to engines with a real manifest, brings an ask no engine produces to the maintainer, and records every routing decision. It is not released publicly until routing has proved reliable.

The rules: `guideline:routing` § Routing Automatically.

## Rationale

The steward's job is to route. A steward that needs a person to deliver its routing has not done its job, and hand delivery is exactly the tedious, error-prone step the steward exists to remove: each carried brief can be dropped, pasted into the wrong session or altered on the way. So carrying is ruled out from the first version, not phased out later.

That leaves the question of how to keep control while the classifier is unproven. Silent automatic routing would let a wrong route run unseen until its result came back; hand delivery would keep control at the cost of carrying. Explaining each route before running it, with the maintainer able to approve or correct, keeps the control hand delivery offered without anyone moving text by hand. Once the steward is publicly released, the explanation stays and the wait ends, since a public user should not have to approve every route of a steward that has already proved reliable.

Routing only to real manifests, rather than to provisional handler cards, removes a format that would have to be migrated later and makes bringing a few real engines online the way to give the steward somewhere to route.

**When to revisit:** if explain-and-approve costs the maintainer more attention than carrying did.

## Options Considered

### Automatic routing, explained and approvable until proved (chosen)

The steward starts the engine session itself; until routing is proved it explains each route first and the maintainer may intervene.

**Advantages**

- No carrying, ever; nothing is lost or altered between sessions.
- The maintainer can still stop a wrong route before work starts.
- Every route is a record, so routing quality is visible from the first request.
- After public release the approval wait ends without changing how routing works.

**Disadvantages**

- The steward must start engine sessions itself from its first version, which is more to build before anything routes.
- Until public release, each route waits on the maintainer's attention.

### Hand delivery until routing is proved (the first plan)

The steward writes a brief; a person opens the target session and pastes the brief's path.

**Advantages**

- Nothing automatic to build first.

**Disadvantages**

- Tedious: a person carries every request.
- Error-prone: a brief can be dropped, misdelivered or altered on the way.
- The steward does not do its own job until a later phase, so its routing is never tested end to end early.

### Silent automatic routing from the first day

The steward routes and starts runs without explaining them first.

**Advantages**

- No approval step; fastest from the start.

**Disadvantages**

- A wrong route runs unseen until its result comes back, while the classifier is still unproven.

### Provisional handler cards in place of manifests

The steward routes to hand-written cards describing engines that are not yet on the kernel.

**Advantages**

- The steward could route before real engines exist.

**Disadvantages**

- A provisional format that would have to be migrated once engines publish manifests.
- Routing would be tested against descriptions rather than engines that do the work.

## Consequences

- The first deliverable is the smallest steward that truly routes: a member states a request, confirms the stated-back ask where the group has that on, and a session starts in the right engine's repository with nobody opening it.
- Every engine the steward routes to needs a manifest before the steward can reach it.
- The approval step ends at public release. A release that keeps approval on, such as a preview, is ruled out (`backlog/public-release-condition.md`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
