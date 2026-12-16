---
guideline_uuid: a822a0dc-ff2a-4848-94c6-b3c20bd21086
guideline_slug: merging-and-changes
title: "Merging and Changes"
record_schema_version: 2
standing: active
governed_by:
  - {record_kind: decision, record_uuid: df74ec28-5019-4e34-a20e-e3e8b9995611, record_title: "One pull request per request per repository, merged by the steward as engines report ready"}
  - {record_kind: decision, record_uuid: e5e3daad-7dd6-4c9f-b7f7-8bd3a66fe0a0, record_title: "Squash merges are off by default, set when the steward is initialized"}
  - {record_kind: decision, record_uuid: 0860b154-2265-43ef-b890-03c2588c4218, record_title: "A member may sign each Change, and a group may opt out"}
  - {record_kind: decision, record_uuid: 0b7cd3a2-ca59-4b76-b690-07fcf7348991, record_title: "The steward commits its operational records directly"}
  - {record_kind: decision, record_uuid: e332d8df-68d5-4a3f-992a-71a946addf8d, record_title: "The maintainer merges for now; after open source each engine may merge its own pull requests"}
  - {record_kind: decision, record_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d, record_title: "The request log goes on a side branch per request, merged with the request's other pull requests"}
  - {record_kind: decision, record_uuid: 88317a4a-07be-4db3-aef2-84cc84bbab28, record_title: "An agent that merges a pull request deletes its branch in the same command"}
---

# Merging and Changes

How a request's work becomes pull requests, how engines' branches are integrated and merged, how Changes stay traceable and are signed, and what the steward commits directly. Read it before changing branches, pull requests, merging or Change records. Why: the Decisions in `related_records`.

## One Pull Request per Request per Repository

- Each request has one pull request per repository it changes.
- Each engine works on its own branch in its own worktree.
- When an engine reports its work ready, the steward integrates that branch into the request branch: it rebases onto the request branch and fast-forwards, so the request branch stays linear. It does not wait for the other engines.
- Where squash merging is on, before an engine reports ready, the tool writes the paths file of each of its Changes (§ Squash Merging). A rebase changes commits, not paths, so the steward does not regenerate it. If a rebase does change a Change's paths (a conflict resolution drops or adds a file), the gate on the pull request fails and the steward asks the engine session that owns the Change to fix it.
- The steward never makes a commit under an engine's Change.
- On a conflict, the work goes back to the engine that owns it, and the steward records the conflict: the repository, the files, the engines and branches involved, and the time lost. These records measure merge-conflict bottlenecks over time.
- The steward orders and times integrations to keep engines working and conflicts few: it integrates as soon as a branch is ready, and keeps each engine's branch current with the request branch.
- The steward hands the relevant request to the engine writing the change, in session, so the engine works from the request and not from a summary.
- Approval is recorded for each Change, not for the pull request. So with the member's agreement, the steward may move an approved Change that others build on into its own pull request and merge it early. A Change moves whole; it is never split across pull requests.
- A request that changes several repositories has one pull request in each, merged referenced side first.
- Whether the steward merges a pull request automatically is configurable per engine.

## Squash Merging

- When a steward is initialized, it sets squash merging off for the repositories it merges into.
- A group may turn squash merging on, per repository, as a setting.
- Every commit carries its one `Change-UUID` trailer, whether squash merging is on or off.
- With squash merging off, a Change has no paths file. Its commits and paths are read from git by trailer.
- With squash merging on, every Change has a paths file (the kernel's Change Decision owns the file and its checks). Each entry names a path and its effect: added, changed, removed, or renamed, with the old path.
- When a group turns squash merging on for a repository, a tool generates the paths files of the Changes already there, once, in one pass over history that groups commits by trailer. From then on each Change has its paths file before its pull request merges.
- When a group turns squash merging off again, the paths files already written are kept; new Changes simply get none.
- With squash merging off, the steward merges by merge commit or rebase. It never squashes, however many Changes the pull request holds.
- The request log's pull request always merges by a merge commit, squash merging on or off (`guideline:reception-and-the-request-log` § The Request Log).
- With squash merging on, the steward does not write or read the squash commit's message to link it. The commit belongs to the Changes whose paths files it adds, and every path it changes must be listed by one of them.
- If a commit on the default branch fails that check, the steward stops merging into that repository until a member repairs or waives the failure.
- A check fetches a pull request's commits only when it needs them. The trailer check (every commit names one Change) and, where squash is on, the paths-file check (each file equals its Change's trailered commits) need them. The default-branch squash check reads one commit and its parent. Record lint and the review battery read the pull request's tree and its diff from the base, not the commits between. Any check that needs commits it cannot resolve, such as a range crossing a shallow clone's boundary, fails rather than passing on an empty answer.

## Signing Changes

- A Change record may carry the signature of the member who approved it: the kernel's mark, under the capability that signs Changes ("Ratification is one mark, backed by a member's grant of a capability", decision_uuid 3ffb5d9b-06a0-4e23-a55a-afc511061d7f). The steward supports it in every repository it merges into, from its first merge.
- Signing is on by default. A group may opt out, per repository, through the kernel's `change_signer` setting, which names who signs each Change: `person` (a member, the default) or `none` (nobody; the guardrail takes its place). Whether to sign is one of the review options asked at initialization (`guideline:initialization-and-installs` § Bringing a Steward Online).
- The hidden-choice guardrail runs on every unsigned Change, whatever the repository's setting. Outside the trial, a signed Change skips it.
- **Trial.** The maintainer signs Changes for 30 days from the first signed Change, measured against the guardrail-only mode, and may opt out earlier. For each Change in the trial the steward records locally whether the signer asked for anything to change before signing, and the hidden-choice guardrail's verdict on the same Change. During the trial the guardrail runs beside each signed Change; its verdict is recorded and never blocks the merge. At the end, or on opting out, the record shows what signing caught that the guardrail did not, and the reverse.

## What the Steward Commits Directly

- The steward commits its operational records directly: a request's log is committed on its side branch with no person's review, and that branch is the request's pull request in the group workspace, merged as § Who Merges says (`guideline:reception-and-the-request-log` § The Request Log).
- Standards, settings and Decisions still go through pull requests, as in any engine.
- The steward is an engine, and follows the kernel's rules for engines in everything else.

## Who Merges

- **Until open source:** the maintainer merges every pull request, unless the group sets `other.pull_requests_merged_by` to `steward` (`registry:steward-configuration-options`; the group's alone, so a member's own setting is refused); then the steward merges a request's pull requests, its request log's among them, when it organizes their merge.
- **After open source:** whether agents merge a pull request once it is ready is configurable per engine.
- **At general availability:** merging by hand is not the default.
- **An agent that merges a pull request deletes its branch in the same command**, with the merge method § Squash Merging gives: `gh pr merge N --merge --delete-branch` for a merge commit (always for the request log's pull request), `--rebase` or `--squash` in place of `--merge` where that section allows them; never a merge followed by a separate deletion. Draft until `decision:2026-12-15-an-agent-that-merges-a-pull-request-deletes-its-branch-in-the-same-command` is ratified.
