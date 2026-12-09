---
backlog_item_uuid: 0deb32c4-e314-4718-be55-6dbf333ab9d6
backlog_item_slug: kernel-change-records-carry-signatures-and-paths-files
title: "The kernel's Change record carries signatures and, where squash is on, a paths file with effects"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-01
discovered_by: "A steward engine session, 2026-12-01"
trigger: "Before the kernel builds the Change record kind (after K2)"
concerns: [change-control]
related_records:
  - {record_kind: decision, record_uuid: 0860b154-2265-43ef-b890-03c2588c4218, record_title: "A member may sign each Change, and a group may opt out"}
  - {record_kind: decision, record_uuid: e5e3daad-7dd6-4c9f-b7f7-8bd3a66fe0a0, record_title: "Squash merges are off by default, set when the steward is initialized"}
  - {record_kind: decision, record_uuid: df74ec28-5019-4e34-a20e-e3e8b9995611, record_title: "One pull request per request per repository, merged by the steward as engines report ready"}
---

# The kernel's Change record carries signatures and, where squash is on, a paths file with effects

## What

The steward's Decisions of 2026-12-01 need three things from the kernel's Change record kind, which the kernel owns and this repository does not edit:

- **Signatures.** A Change record may carry the kernel's mark, and the hidden-choice guardrail runs on each unsigned Change, whatever the repository's setting. During the 30-day signing trial it also runs beside each signed Change, recorded and never blocking. Today `change_signer` (`person` or `none`) says only what a repository expects, not whether a given Change was signed (`decision:2026-12-01-a-member-may-sign-each-change-and-a-group-may-opt-out`).
- **The paths file only where squash is on**, each entry recording its effect (added, changed, removed, or renamed with the old path), a tool that generates paths files once for existing Changes when a group turns squash on, and the files already written kept when it is turned off (`decision:2026-11-27-squash-merges-are-off-by-default`).
- **No regeneration after a rebase.** Nobody but the engine that owns a Change commits under it; a mismatched paths file fails the gate and goes back to that engine (`decision:2026-11-27-one-pull-request-per-request-per-repository`).

## Why It Matters

The steward merges Changes under these rules from its first merge. If the kernel builds the Change kind without them, the steward cannot record which Change a member signed, and the paths-file gate checks the wrong thing.

## Context to Resume

- The kernel's Decision "A guardrail may run only where nobody signs each Change" (decision_uuid 6c5a68c0-c7a3-44f6-9652-26ce39427a7d) says "until Change records carry signatures, the repository's `change_signer` is what says so". That is the deferral the maintainer overruled on 2026-12-01.
- The kernel's design draft for Change, Assumption, objection and waiver names the setting differently, and in `.engine-lint.yaml`. The maintainer confirmed on 2026-12-04 the kernel Decision's form: `change_signer`, `person` or `none`, in `.engine-review.yaml`. The draft needs aligning to it.
- The kernel's hidden-choice guardrail and its `unsigned_changes_only` flag hold the guardrail wherever `change_signer` is `person`. Under the steward's Decision it runs on each unsigned Change whatever the setting, and beside each signed Change during the trial.
- The same draft gives every Change a paths file in every repository, paths only, with the steward regenerating it after a rebase, and has the scaffold's CI fetch every pull request's commits. The 2026-12-01 rulings reverse each of these.

## Intended Shape

- The Change kind's fields include the optional mark; lint requires it where `change_signer: person` unless the hidden-choice guardrail passed the Change.
- During the trial the guardrail's verdict on a signed Change is recorded and never blocks.
- The paths file records an effect per entry, a rename with its old path, and is required only where squash merging is on. Where squash is off, lint neither requires one nor flags one kept from when it was on.
- A generation command walks history once, grouping commits by `Change-UUID` trailer, and writes the missing paths files.
- Each check states whether it needs the pull request's commits; those that do fail closed when the range cannot be resolved.
