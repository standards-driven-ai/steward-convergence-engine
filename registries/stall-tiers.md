---
registry_uuid: 3167cf01-a3db-407b-888d-ba4886c7ea84
registry_slug: stall-tiers
title: "Stall Tiers"
record_schema_version: 1
standing: active
---

# Stall Tiers

The tiers a group chooses from for stall detection, with the values each sets. Backed by `decision:2026-11-25-stalls-are-repeats-without-progress-in-three-tiers`. What each value means and that `standard` is the default: `guideline:queues-efforts-and-stalls` § Stalls; the values are starting points until tested against saved runs.

| Value | Meaning |
| --- | --- |
| `quick` | Patience 2 repeats; cap 5 for cheap loops; 2 rounds with nothing learned |
| `standard` | Patience 3 repeats; cap 10 for cheap loops; 2 rounds with nothing learned |
| `relaxed` | Patience 5 repeats; cap 30 for cheap loops; 3 rounds with nothing learned |
