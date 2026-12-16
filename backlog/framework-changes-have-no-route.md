---
backlog_item_uuid: a892acc8-b2e0-4958-82f8-1c786c106f7e
backlog_item_slug: framework-changes-have-no-route
title: "A change owned by the kernel or another framework repository has no route"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-15
discovered_by: "The maintainer's steward request of 2026-12-15"
trigger: "The next ask whose result is a change to the kernel or another framework repository"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: 85afb468-9423-43f6-a016-2d3cd9ed0bea, record_title: "A change needed in another repository reaches it through the steward"}
---

# A change owned by the kernel or another framework repository has no route

## What

`steward-route record` has no route for an ask whose result is a change owned by the kernel or another framework repository. Classified to the result kind `repository-change`, it is recorded as `unproduced-kind` and exits 3 (`pattern:steward-route-commands` § Exit Codes), since no catalogued engine produces that kind, although `guideline:routing` § A Change Needed in Another Repository says the steward passes such a change on to where it belongs.

## Why It Matters

The asks the steward most often carries between repositories are exactly these, and each one recorded as unproduced is brought back to the member instead of being routed, so the steward cannot act on its own rule; a steward that then does the change itself breaks `decision:2026-12-15-a-steward-session-acts-only-as-the-steward`.

## Context to Resume

- Where it came from: seen in a steward session before 2026-12-15 (result kind `repository-change`), raised in the maintainer's steward request of 2026-12-15 (request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`).
- The code: `record_routing` in `src/steward_convergence_engine/routing/operations.py` routes only to a catalogued engine whose `produced_result_kinds` lists the kind; the kernel and the standards repository are not engines with result kinds.
- **Defined target:** a route whose target is a repository rather than an engine: the catalog (or a list beside it) names each framework repository and what it owns (the kernel's `guideline:repository-routing`), `record` accepts a repository change routed to one of them, records it as a `routing-decision` naming the repository, and `start` starts a session in that repository's checkout; where the repository is not available locally, the steward opens an issue on it, as § A Change Needed in Another Repository says.
- **Known gap meanwhile:** such asks are recorded as `unproduced-kind` and brought to the member, who starts a session in the owning repository by hand.
- **Open:** whether `repository-change` is a result kind at all, or a route of its own; whether framework repositories publish a catalog entry like engines.

## Intended Shape

A repository route in `steward-route`, its event fields in `pattern:request-log-event`, routing corpus cases for kernel and standards changes, and the procedure step in `pattern:acting-as-the-steward`.
