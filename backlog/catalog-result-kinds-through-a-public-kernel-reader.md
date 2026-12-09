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
trigger: "The next kernel pin move, or any change to the kernel's discovery cache"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
---

# Read each catalogued engine's result kinds through a public kernel reader

## What

`steward_convergence_engine.routing.catalog` imports the kernel's engine-catalog code rather than reimplementing it: `cache.open_cache`, `cache.default_cache_path`, `cache.latest_engines`, `cache.find` and `cache.CachedEngine`. Manifests are read only by the kernel, through `engine-catalog read-engine` and `fetch`. Two pieces of coupling remain:

1. The kernel offers no public way to list one cached engine's result kinds, so the steward calls `cache.find(conn, [])`. It relies on an empty word list matching everything.
2. The steward repeats the kernel's literal provided-kind name `result-kind`, which the kernel writes in its private `_provided_rows`.

## Why It Matters

If the kernel renames that provided kind, makes `find` require words, or changes how latest engines are chosen, `steward-route catalog` and its result-kind check would change or break. A change to the parsing of manifests or catalogs would not affect the steward. `tests/test_steward_route.py` builds its cache with the kernel's own `store_direct_read`, so a pin move that breaks either assumption fails the tests rather than routing.

## Context to Resume

- `CachedEngine` carries no `produced_result_kinds`.
- The only public reader of the `provided` table is `find`.

## Intended Shape

**Target:** a kernel change in which `cache.latest_engines` returns each engine with its `produced_result_kinds`, or a public `cache.result_kinds(conn, engine)`, with the provided-kind names as public constants. `routing.catalog` then calls that and drops its `find([])` call and its `RESULT_KIND` literal. **Gap until then:** the two assumptions above, guarded by the tests.
