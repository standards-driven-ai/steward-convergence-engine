---
decision_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834
decision_slug: 2026-12-03-the-request-log-is-a-record-of-events
title: "The request log is a record of events in the group workspace, built to be shared across hosts"
record_schema_version: 1
scope: repository
decided_on: 2026-12-03
concerns: [repository-structure]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# The request log is a record of events in the group workspace, built to be shared across hosts

## Challenge Statement

The steward needs a log of every request, whether complete, in flight, abandoned or closed early, and of the engine sessions tied to each, with their markers and metadata. It runs on one host today and must work across hosts later with no rewrite. The plan had left open whether operational records are committed. A log made of files that are edited in place cannot be shared between two hosts without conflicts, and a request's words are personal to the group and may not enter an engine's repository.

## Decision

The request log lives in the group workspace and is a record of events, one immutable file each, from which current state is derived. States belong to asks; what is true of one machine stays beside the record, git-ignored.

The rules: `guideline:reception-and-the-request-log` § The Request Log; the ask states: `registry:ask-states`.

## Rationale

The log has to be designed once for the network it will eventually run on, and it has to keep a group's words in the group's own workspace. Both point the same way: a record that is only ever added to, kept where the group's personal content already lives.

Files that are only ever added merge without conflict in any store that can hold files, so two hosts can write the same request's log without coordination beyond who holds it. Deriving state means a view can change without migrating the record. Keeping machine-local values out is what lets a session continue on another host. Committing events as they happen, rather than keeping state only on one machine, makes every routing decision a record and means a lost machine does not lose the log; operational records state what happened and decide nothing, so they need no pull request.

**When to revisit:** when a second host first writes to a log; if reading every event to derive state becomes slow.

## Options Considered

### Events added and never edited; state derived (chosen)

**Advantages**

- Shareable across hosts without a rewrite, since added files never conflict.
- A full history for free; a view can change without migrating the record.
- Survives the loss of a machine, since events are committed.

**Disadvantages**

- More files; state must be computed, and may need a local cache.
- Old events accumulate until an archive is built.

### One file per request, edited as things change

**Advantages**

- Easy to read by eye; current state is the file.

**Disadvantages**

- Two hosts editing one file conflict, so sharing across hosts would need a rewrite.
- The history is only in version control.

### Local state only, nothing committed

**Advantages**

- No commits from a program; nothing to merge.

**Disadvantages**

- Routing decisions would not be records, against `decision:2026-11-23-the-steward-routes-automatically`.
- A lost machine loses the log, and another host cannot read it.

## Consequences

- The steward's program commits on its own within the workspace, which the plan had only proposed.
- Tools that show the log (and later the interface) read derived state.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
