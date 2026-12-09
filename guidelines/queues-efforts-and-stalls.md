---
guideline_uuid: 138fe626-c315-4e3b-ab44-aefbb2368fcf
guideline_slug: queues-efforts-and-stalls
title: "Queues, Efforts and Stalls"
record_schema_version: 1
standing: active
related_records:
  - {record_kind: decision, record_uuid: 50204067-96bd-4fa0-a750-81c859cae914, record_title: "The steward tracks efforts against the group's goals and carries what a person starts to completion"}
  - {record_kind: decision, record_uuid: 61c97c46-76b5-4c00-aa67-df6a15645cce, record_title: "Work is queued by priority within usage windows, with a cut line the requester can see"}
  - {record_kind: decision, record_uuid: 66edee94-431a-4011-ba71-66ab0be41915, record_title: "A stall is a step repeating without progress or rounds that learn nothing, judged in three configurable tiers"}
---

# Queues, Efforts and Stalls

How the steward tracks a group's efforts against its goals, queues work within usage windows, and detects and handles a stall. Read it before changing efforts, the queue, usage settings or stall detection. Why: the Decisions in `related_records`.

## Efforts

- **Efforts.** The steward tracks collections of requests (efforts) and their status, and how each effort relates to the group's goals. Not every request is a project, and an effort may start small. No fixed hierarchy is forced on how an effort is entered.
- **The interview.** Initialization's interview captures the group's goals, priorities and standing constraints, and the specific ideas and efforts the group already has in mind, so later work ties back to them.
- **People drive; the steward carries it through.** People start the work. Once something is started, the steward coordinates it to completion, and by default agents carry it as far as they can. If something costs more than expected or meets obstacles, the steward may pause and report back, as the group configures.

## Queues and Usage Windows

- **Queues.** A group may run any number of parallel queues. Work is never limited by a count of runs.
- **Estimates and a cut line.** The steward estimates each item's usage, tracks what it actually uses, and shows a cut line: what is in flight now and what waits. A member may slot an item in. If usage remains once the in-flight items are done, work continues down the list.
- **Windows.** Keeping a reserve on the five-hour or weekly window is an option. Using the windows fully and resuming when they refresh is also allowed.
- **Large and small items.** A large item may straddle a window when it is the higher priority. Smaller items fill a window only while large items are in flight, only where they fit safely, and only where they block no large item. When choosing the one next item, the top priority wins.
- **Queue notices.** When work queues, the steward tells the requester. Anyone may ask what is in the queue at any time.
- **Settings.** Whether a run that reaches the top of its size class moves up or pauses, each window's reserve mode, and whether full use may spill into paid credits are each configurable. Run budgets are optional.
- **Who marks urgent.** Anyone holding the permission may mark an item urgent or lift a stall. By default the group's ratifier holds it; a group may change that.
- **Login and models.** The runner uses a full subscription login, so usage can be read. A model meant for a purpose is waited for, not swapped; using the most capable model on mechanical work is an optimization to fix.

## Stalls

- **A repeating step.** A step meant to happen once that repeats without progress is a stall once it reaches the tier's patience. Repeats that keep getting closer continue, up to the tier's cap for cheap loops, then pause.
- **Non-convergence.** Rounds that yield new learning continue. Rounds with nothing learned are a stall once they reach the tier's limit.
- **Tiers.** Three tiers, `quick`, `standard` and `relaxed`, each set the patience, the cap for cheap loops and the rounds with nothing learned. Their values are in `registry:stall-tiers`.
- The tier is configurable; `standard` is the default. The values are labelled starting points until tested against saved runs.
- A stall pauses the work and asks for help. A member holding the permission lifts it.
