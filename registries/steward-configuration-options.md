---
registry_uuid: 1d82be9b-a605-4b5c-81ef-5e1b2950b81c
registry_slug: steward-configuration-options
title: "Steward Configuration Options"
record_schema_version: 1
standing: active
---

# Steward Configuration Options

The steward's own options of the group's `group-configuration.yaml`, which sit under `engines.steward` in that file, in the kernel's shape: a key starts with its tier's section, and the kernel's reader takes each option's values and default from its row (the kernel's `guideline:configuration` § Group Configuration). Backed by `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace`, which sets the first tier.

## group-configuration.yaml

| Key | Values | Default | Ruled by | Description |
| --- | --- | --- | --- | --- |
| `set_at_initialization` | Mapping | Not set | `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` | The steward's options initialization asks a member to choose |
| `set_at_initialization.review_changes_and_assumptions` | `true` or `false` | `true` | `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` | Whether the steward brings each Change and each recorded Assumption to the member to review. Off, they are recorded and can be read, but the steward does not ask the member to review them |

Initialization's other first-tier questions are answered by settings with homes of their own, so they are not repeated here:

- **Where the group workspace lives:** this machine's workspace directory and `members_and_grants_workspace_uuid` in each repository's `.engine-lint.yaml` (the kernel's `guideline:members-and-grants` § Where Members and Grants Are Read). On a machine where the steward's checkout names none, `STEWARD_GROUP_WORKSPACE_UUID` in the steward session's environment names it for `steward-route` (`guideline:routing` § The Routing Tool); either way the path comes from this machine's workspace directory.
- **Who signs each Change:** `change_signer` (`person` or `none`) in the repository's `.engine-review.yaml`, cascading by directory (the kernel's `registry:configuration-keys`).
- **Whether to read a Decision before ratifying it, or state it to an agent:** the kernel's own option, `set_at_initialization.ratification`.

Stating each request back to the member, and waiting for confirmation, is not an option: it is always on (`decision:2026-12-09-every-ask-is-stated-back-and-confirmed-before-routing`).
