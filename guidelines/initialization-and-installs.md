---
guideline_uuid: cd1d1db5-5ef4-4636-85b5-e1e928c0beaf
guideline_slug: initialization-and-installs
title: "Initialization and Installs"
record_schema_version: 1
standing: active
related_records:
  - {record_kind: decision, record_uuid: 8880d096-1d7d-449d-aa99-c7dfeb430d36, record_title: "A steward serves a group of several people, from major version 1"}
  - {record_kind: decision, record_uuid: c0ecb34b-6868-4b31-9568-d222950789b4, record_title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces"}
  - {record_kind: decision, record_uuid: c1ba09d4-a998-4924-b1e3-04196f434075, record_title: "Sharing an ask's restatement with the member is an option, off by default, and never holds routing"}
  - {record_kind: decision, record_uuid: a52dbe70-eedd-4f4a-ba6f-64eef0f89bba, record_title: "Installing engines never leaves one unusable, and standards come as defaults or a guided selection"}
  - {record_kind: decision, record_uuid: 25c1feeb-c343-478b-b3f9-f8e2dde6d196, record_title: "Releases wait fourteen days before install, except a first install and announced security patches"}
  - {record_kind: decision, record_uuid: 792bf858-e596-4475-a414-94ae9d3dedb0, record_title: "Installed-version conflicts take a non-breaking upgrade path, or come to the group as options"}
  - {record_kind: decision, record_uuid: 65aa5c15-f328-4d10-8e03-56808f99d393, record_title: "The steward shares a deprecation notice when an installed engine's release carries one"}
---

# Initialization and Installs

How a steward serves its group, is brought online, installs engines, the kernel and standards packages, and handles their later releases. Read it before changing initialization, the group workspace, or how releases are installed and upgraded. Why: the Decisions in `related_records`.

## The Group

- Several people are supported in major version 1, though not in the very first iteration. The design anticipates them now, so the schema is not cornered.
- Where an agent can act for anyone in a legal sense, the steward may act as the group's agent.
- An organization that is a member of a group decides through people it delegates.

## Bringing a Steward Online

- Bringing a steward online requires naming one workspace. The steward does not route until it is named.
- That workspace holds the group's members, their grants, member configuration including opt-ins, and the directory of workspaces (each workspace's UUID, its local path, and who can read it).
- Opt-ins take effect once the workspace is named; before that, every opt-in is off.
- Configuration options come in three tiers, defined in the kernel's `registry:configuration-option-tiers`; the steward's own options sit under `engines.steward` in the group's `group-configuration.yaml`, each listed in `registry:steward-configuration-options` with the setting that answers it. Initialization asks the member to set the first tier, which includes where the workspace lives and how the member wants to review: whether to review Changes and Assumptions, and whether to sign each Change (`guideline:merging-and-changes` § Signing Changes); whether the steward shares each ask's restatement with them as it routes it (`guideline:routing` § Asks); whether to read a Decision record before ratifying it, or to state their decision to the agent and have that statement count as ratification.
- Initialization points to where the other options can be reviewed and changed, may offer to walk the member through them, and applies the defaults for every option the member doesn't set, including the merge setting (`guideline:merging-and-changes` § Squash Merging).
- Initialization turns on git's commit-graph with changed-path filters in each clone it sets up, once per clone (`uv run --frozen engine-versions prepare`; the kernel's `guidelines/versioning.md` § The Index), since a clone does not copy them and version and history questions need them.
- A member holding `relocate-members-and-grants` may name a different workspace at any time; the steward records the move.
- The named workspace may delegate: a group within an organization manages members and grants within its own bounds and none outside them.

## Installing Engines and Standards

- **Never unusable.** A download never leaves an engine unusable.
- **Standards at install.** When the group has not supplied its standards (a curated official or unofficial list, or its own selection), the steward offers to install the defaults or to help select. It starts with a recommendation when the interview already supports one, and asks more questions when needed.
- **Engines help.** The steward may talk with engines during initialization, since an engine knows its discipline. After initialization, an engine that needs standards the group does not have, such as a stack the downloaded standards do not cover, fetches more where they exist.
- **Replaceable.** Standards that help an engine select standards have defaults the steward may download after asking whether to take the defaults or explore. A private or unofficial replacement may be offered at any time.

## Release Age

- By default, the steward installs a release of an engine, the kernel or a standards package only once it is at least 14 days old. The period is a setting.
- **First install.** A first-time installer is not made to wait: the first release of something can be installed as soon as it is released, and a group installing something for the first time installs the current release even when it is younger than the period.
- **Later releases** wait through the period.
- **Security patches** are the exception for later releases: a release that fixes a security problem and carries a public announcement of it may be installed before the period ends. A member signs off on each such early install. A release presented as a security patch with no announcement from its source is treated as suspect.
- When the steward holds back a release, it says so and says when the release becomes eligible.

## Installed-Version Conflicts

- When an upgrade path exists that breaks nothing installed, the steward takes it.
- When installed versions conflict with no clear upgrade path, or when the group's advanced configuration asks to decide, the steward presents the options to the group with the trade-offs of each, and waits for the group's choice.
- Pin updates are a separate process, never made by many parallel agents; after one merges, in-flight work rechecks against the new pins.

## Deprecation Notices

- When a release of an installed engine, kernel or standards package carries a deprecation notice, the steward tells its group when it first sees the notice.
- The message says what is deprecated, from which release, when it is to be retired, and what replaces it, as the notice states.
- The steward records that the notice was shared, so it is not repeated with every release that carries it.
