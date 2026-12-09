---
backlog_item_uuid: a2cd4982-73ee-42e1-908d-e9a3b457a3c1
backlog_item_slug: group-configuration-reader-at-the-kernel-pin
title: "Initialization asks the steward's first-tier options through the kernel's setup"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-08
discovered_by: "A steward engine session, 2026-12-08"
trigger: "The kernel's engine-config setup can ask an engine's own first-tier options beside its own"
concerns: [repository-structure]
related_records:
  - {record_kind: registry, record_uuid: 9cac8875-5d5c-49d0-8409-70b5b5c51379, record_title: "Configuration Option Tiers"}
  - {record_kind: registry, record_uuid: 1d82be9b-a605-4b5c-81ef-5e1b2950b81c, record_title: "Steward Configuration Options"}
---

# Initialization asks the steward's first-tier options through the kernel's setup

## What

The steward's options are read with the kernel's group configuration reader: `steward_convergence_engine.configuration.preferences` joins `registry:steward-configuration-options` (keys under `engines.steward`) to the kernel's options and resolves a member's review preferences. What is left is setup: the kernel's `engine-config setup` asks only the kernel's own first tier (`kernel_options()`), and runs in the group workspace, which holds no engine's option registry. So initialization cannot yet ask either of the steward's first-tier options: `review_changes_and_assumptions` (default on) and `share_restated_asks` (default off). A group sets them by editing `group-configuration.yaml` under `engines.steward`.

## Why It Matters

Until setup asks them, a member meets the steward's two first-tier choices only by reading the registry, and each stays at its default unless someone writes it in by hand: Changes and Assumptions are reviewed, and restatements are not shared. A member who would want to see each restatement, or not to review Changes and Assumptions, is never asked.

## Context to Resume

- The other first-tier questions are answered by the kernel's `set_at_initialization.ratification`, `change_signer` and the machine's workspace directory (`registry:steward-configuration-options`).
- Every citation of `registry:configuration-option-tiers` resolves at the current pin.

## Intended Shape

A kernel change: `engine-config setup` takes the option registries of the group's engines (for example, from each engine's pinned package or a path it is given) and asks their first tier beside the kernel's, validating the file against all of them, as `GroupConfiguration` already does. Then initialization names the steward's registry, and this item is deleted.
