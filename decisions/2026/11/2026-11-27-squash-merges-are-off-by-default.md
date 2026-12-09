---
decision_uuid: e5e3daad-7dd6-4c9f-b7f7-8bd3a66fe0a0
decision_slug: 2026-11-27-squash-merges-are-off-by-default
title: "Squash merges are off by default, set when the steward is initialized"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Squash merges are off by default, set when the steward is initialized

## Challenge Statement

Every commit carries exactly one `Change-UUID` trailer, so a commit belongs to one Change and its SHAs and paths can be derived from git. A squash merge folds many commits, and so many Changes, into one, breaking that link. Some groups and hosts still prefer squash merges, so the steward needs a default, a way to change it, and a way to keep each Change's paths traceable where squashing is allowed. Whatever keeps them traceable must stay fast as history grows to millions of commits, and must not spend output tokens on every Change in repositories that never squash.

## Decision

Squash merging is set off at initialization and may be turned on per repository. Every commit carries one `Change-UUID` trailer; a Change has a paths file only where squash is on, generated once for existing Changes when it is turned on and kept when it is turned off. A squash commit is linked by the paths files it adds, never by its message, and checks fetch commits only when they need them and fail closed when they cannot resolve them.

The rules: `guideline:merging-and-changes` § Squash Merging.

## Rationale

The aim is that every Change stays traceable to the commits and paths it made, at any history size, without paying in output tokens for a record git already holds. The options differ on where that record lives: in git alone, in a file beside every Change, or in a file only where a squash would otherwise erase it.

Squash is off by default because it folds many commits into one. With it off, every commit on the default branch still names its one Change, so a line of code can be traced to its commit and to its Change.

With squash off, git already holds every Change's commits and paths, and their relationship to the Change, so a paths file would repeat it and cost output tokens on every Change. What is given up is a single rule for every repository, and a Change's paths readable in one file at any history size. Finding an old Change's commits without a range reads every commit message: about 1 s at 100,000 commits and 10 s at a million (about 10 µs per commit, measured on one machine on 2026-11-29), and it needs full history. That lookup is needed only to audit, revert or object to an old Change, and for the one-time generation when squash is turned on. Checks on a pull request read only its range, which stays flat as history grows.

With squash on, a squash erases the Change's commits, so the paths file is their record afterwards. A check on every pull request compares it with the Change's commits, the last moment those commits exist. Each entry records its effect because the file then carries the relationship git would have held; a rename keeps its old path so it does not read as an unrelated removal and addition.

Paths files are kept when squash is turned off because they are small and still correct: the Changes they describe have not changed, and deleting them would be a change with nothing to gain. New ones are not written for the same reason none are written while squash is off.

Generating paths files when squash is turned on, rather than writing them all along, is a one-time cost, about 10 s at a million commits by the same measurement, against output tokens spent on every Change in every repository that never squashes.

The host writes a squash commit's message and lets the person merging edit it. So the steward reads the link from what the commit adds, not from what its message says.

No exception allows a squash for a pull request with exactly one Change. One setting decides, the host's merge buttons match it, and lint needs no rule that counts Changes.

Fetching commits only for the checks that read them keeps CI cheap where no check needs history; failing closed keeps a shallow checkout from passing a check it could not run.

**When to revisit:** if a host or a group's policy makes squash merging the norm; if auditing, reverting or objecting to old Changes becomes frequent enough, or history large enough, that the lookup slows work; if the one-time generation takes far longer than measured.

## Options Considered

### Off by default, configurable, with a paths file only where squash is on (chosen)

**Advantages**

- One commit, one Change, by default, so any line traces to its commit and its Change.
- Where squash is off, nothing is stored that git already holds, and no output tokens are spent on paths.
- Turning squash on later costs one generation pass (about 10 s at a million commits), a one-time cost that would be acceptable even at several minutes.
- A squash commit is linked without trusting its message.
- Where squash is on, each path's effect (added, changed, removed, renamed) survives the squash.

**Disadvantages**

- The steward must set a repository setting at initialization.
- Two rules: lint must read the merge setting to know whether paths files are required.
- Where squash is off, finding an old Change's commits grows with history and needs full history.
- Turning squash on needs a one-time generation pass before the first squash merge.

### A paths file for every Change, in every repository

**Advantages**

- One rule for paths in every repository.
- An old Change's paths are one file read, at any history size and in a shallow clone.
- Nothing to generate when the setting changes.

**Disadvantages**

- Where squash is off, the file repeats what git holds, costs output tokens on every Change in every repository that never squashes, and needs a check to stay true.

### Delete the paths files when squash is turned off

**Advantages**

- A repository with squash off holds no paths files at all.

**Disadvantages**

- Removes small files that are still correct, and turning squash on again regenerates them.

### A squash for a pull request with exactly one Change, where squash is off

**Advantages**

- Short history for small pull requests.

**Disadvantages**

- A second rule beside the setting, which the host's merge buttons cannot express.

### Link a squash commit through its message

**Advantages**

- No paths file: the squash commit's message names the Changes it holds.

**Disadvantages**

- The host writes a squash commit's message and lets the person merging edit it, so the link rests on text anyone can change at merge time.

### Allow squash merging everywhere

**Advantages**

- Short histories.

**Disadvantages**

- No commit names a single Change, and a paths file can never be checked again after the merge.

## Consequences

- Initialization (`decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace`) includes the merge setting.
- Change records gain no paths field. Where squash is on, each Change has a paths file.
- Turning squash on runs the generation tool once before the first squash merge.
- Lint reads the merge setting to decide whether paths files are required and whether a squash commit is allowed. With squash off it requires none and does not flag those kept from when squash was on.
- The steward stops merging into a repository whose default branch fails the squash check, until a member repairs or waives it.
- Each check declares whether it needs the pull request's commits; CI fetches them only for those.
- The kernel's Change record needs these rules (`backlog/kernel-change-records-carry-signatures-and-paths-files.md`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
