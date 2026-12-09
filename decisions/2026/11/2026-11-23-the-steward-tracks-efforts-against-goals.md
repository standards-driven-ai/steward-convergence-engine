---
decision_uuid: 50204067-96bd-4fa0-a750-81c859cae914
decision_slug: 2026-11-23-the-steward-tracks-efforts-against-goals
title: "The steward tracks efforts against the group's goals and carries what a person starts to completion"
record_schema_version: 1
scope: repository
decided_on: 2026-11-23
concerns: [session-conduct]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The steward tracks efforts against the group's goals and carries what a person starts to completion

## Challenge Statement

`decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed` treats each ask on its own. A group's work also comes in collections: ongoing efforts with no end date, projects, campaigns, releases, down to a single interface change. Without a notion of efforts, nobody can see everything that is open or how the work serves the group's goals. Ideas a group already has before it starts with the steward would also be lost, and nothing would say who keeps started work moving.

## Decision

The steward tracks efforts, collections of requests, against the group's goals captured in the initialization interview. People start the work; once started, the steward carries it to completion, pausing to report back as the group configures.

The rules: `guideline:queues-efforts-and-stalls` § Efforts.

## Rationale

A group needs to see everything that is open, so the data has to be well organized from the start, before any view of it is built. Efforts give the steward the unit people actually think in, and tying them to goals lets a group see whether its work moves what matters. Small ideas can grow into large efforts, so no fixed hierarchy is forced on how an effort is entered. Capturing a group's existing ideas at the interview keeps them from being lost before the first request and lets everything later tie back to them.

People decide what to start, and once they have, the steward's job is to see it done, carrying it as far as agents can by default. Pausing to report back when something costs more than expected or meets obstacles is a group's choice, not a default, because many groups want work finished rather than checked on.

**When to revisit:** when the effort taxonomy is designed, drawing on project-management tools.

## Options Considered

### Efforts tied to goals, captured from the interview (chosen)

**Advantages**

- Everything open can be seen and tied to a goal.
- Ideas a group already has are captured before the first request.
- An effort can start small and grow, with no hierarchy forced on it.

**Disadvantages**

- An effort structure must be designed and kept current.

### Requests only

**Advantages**

- Nothing more to model.

**Disadvantages**

- No view of what is open across requests or of progress toward goals.
- Ideas the group brings to the steward have nowhere to live until they become requests.

## Consequences

- An effort taxonomy is still to be designed; it is not forced through a fixed hierarchy.
- The view over efforts is a backlog item (`backlog:member-interface-for-efforts-and-messages`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
