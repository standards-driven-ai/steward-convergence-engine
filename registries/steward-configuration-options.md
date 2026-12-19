---
registry_uuid: 1d82be9b-a605-4b5c-81ef-5e1b2950b81c
registry_slug: steward-configuration-options
title: "Steward Configuration Options"
record_schema_version: 1
standing: active
---

# Steward Configuration Options

The steward's own options of the group's `group-configuration.yaml`, which sit under `engines.steward` in that file, in the kernel's shape: a key starts with its tier's section, and the kernel's reader takes each option's values and default from its row (the kernel's `guideline:configuration` § Group Configuration). Backed by `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace`, which sets the first tier, `decision:2026-12-09-sharing-an-asks-restatement-is-an-option-that-never-holds-routing`, `decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request`, and `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`.

## group-configuration.yaml

| Key | Values | Default | Ruled by | Description |
| --- | --- | --- | --- | --- |
| `set_at_initialization` | Mapping | Not set | `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` | The steward's options initialization asks a member to choose |
| `set_at_initialization.review_changes_and_assumptions` | `true` or `false` | `true` | `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` | Whether the steward brings each Change and each recorded Assumption to the member to review. Off, they are recorded and can be read, but the steward does not ask the member to review them |
| `set_at_initialization.share_restated_asks` | `true` or `false` | `false` | `decision:2026-12-09-sharing-an-asks-restatement-is-an-option-that-never-holds-routing` | Whether the steward shares each ask's restatement with the member, in the member's words, as it routes the ask. Sharing never holds routing: the steward does not wait for a confirmation. Off, the route report alone tells the member how each ask was understood and routed |
| `other` | Mapping | Not set | `decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request` | The steward's options whose default applies until it is changed |
| `other.manual_compaction` | `refuse`, `save-then-compact` or `compact-without-saving` | `refuse` | `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded` | What a manual compaction of a steward session does first. `refuse`: it is refused once, and the member is offered three choices: save open items as threads, then compact; compact without saving; or change their own setting to one of the other two values. `save-then-compact`: it is refused once, and the session saves open items as threads and compacts again, without asking. `compact-without-saving`: it goes ahead at once, the summary told what to keep. A member may set their own value, which the session applies at once (`task threads -- manual-compaction`); a group allowing or forbidding member differences is deferred (`backlog:member-differences-in-steward-settings`). An automatic compaction is never refused (`guideline:threads` § Before Compaction) |
| `other.pull_requests_merged_by` | `maintainer` or `steward` | `maintainer` | `decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request` | Who merges a request's pull requests, its request-log pull request among them, until open source. `steward`: the steward merges them when it organizes their merge. The group's alone (`guideline:merging-and-changes` § Who Merges; the kernel's `backlog:group-and-personal-settings`) |

Initialization's other first-tier questions are answered by settings with homes of their own, so they are not repeated here:

- **Where the group workspace lives:** this machine's kernel settings name it, for routing and for members and grants alike (the kernel's `guideline:configuration` § This Machine's Settings).
- **Who signs each Change:** `change_signer` (`person` or `none`) in the repository's `.engine-review.yaml`, cascading by directory (the kernel's `registry:configuration-keys`).
- **Whether to read a Decision before ratifying it, or state it to an agent:** the kernel's own option, `set_at_initialization.ratification`.
