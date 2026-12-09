---
backlog_item_uuid: da24b02b-1f94-4e52-8b24-47389ea12908
backlog_item_slug: catalog-result-kinds-through-a-public-kernel-reader
title: "Read each catalogued engine's result kinds through a public kernel reader"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [debt]
discovered_on: 2026-12-09
discovered_by: "A steward engine session building steward-route, 2026-12-09"
trigger: "The kernel pin moves to a commit with a public catalog reader for result kinds (the kernel branch kernel/machine-group-and-bounds is building one), or any change to the kernel's discovery cache"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
---

# Read each catalogued engine's result kinds through a public kernel reader

## What

`steward_convergence_engine.routing.catalog` imports the kernel's engine-catalog code rather than reimplementing it: `cache.open_cache`, `cache.default_cache_path`, `cache.latest_engines`, `cache.find` and `cache.CachedEngine`. Manifests are read only by the kernel, through `engine-catalog read-engine` and `fetch`. Two pieces of coupling remain, both in the kernel's `discovery/cache.py` at the pinned commit `9ee3324761b3ba2c1aac9cb47848f4238f87ff20`:

1. The steward calls `cache.find(conn, [])` to list each cached engine's result kinds. It relies on an empty word list matching everything: `find` keeps a row when `all(...)` holds over the words given, which is true for none ([`find`, lines 258–278](https://github.com/standards-driven-ai/convergence-engine-kernel/blob/9ee3324761b3ba2c1aac9cb47848f4238f87ff20/src/convergence_engine_kernel/discovery/cache.py#L258-L278)).
2. The steward repeats the literal provided-kind name `result-kind`, which the kernel writes in its private `_provided_rows` ([lines 133–134](https://github.com/standards-driven-ai/convergence-engine-kernel/blob/9ee3324761b3ba2c1aac9cb47848f4238f87ff20/src/convergence_engine_kernel/discovery/cache.py#L133-L134)).

## Why It Matters

If the kernel renames that provided kind, makes `find` require words, or changes how latest engines are chosen, `steward-route catalog` and its result-kind check would change or break. A change to the parsing of manifests or catalogs would not affect the steward. `tests/test_steward_route.py` builds its cache with the kernel's own `store_direct_read`, so a pin move that breaks either assumption fails the tests rather than routing.

## Context to Resume

- At the pin, `CachedEngine` carries no `produced_result_kinds` ([lines 71–85](https://github.com/standards-driven-ai/convergence-engine-kernel/blob/9ee3324761b3ba2c1aac9cb47848f4238f87ff20/src/convergence_engine_kernel/discovery/cache.py#L71-L85)).
- At the pin, a search of `src/convergence_engine_kernel/` for `FROM provided` finds one query, in `find`; no other public function reads the `provided` table.
- The maintainer has asked the kernel for a public catalog reader for result kinds and bounds, on the kernel branch `kernel/machine-group-and-bounds`.

## Intended Shape

**Target:** a kernel change in which `cache.latest_engines` returns each engine with its `produced_result_kinds`, or a public `cache.result_kinds(conn, engine)`, with the provided-kind names as public constants. `routing.catalog` then calls that and drops its `find([])` call and its `RESULT_KIND` literal. **Gap until then:** the two assumptions above, guarded by the tests.
