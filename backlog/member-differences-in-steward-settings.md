---
backlog_item_uuid: 879f76e4-16f1-48f6-b526-f4741205c00b
backlog_item_slug: member-differences-in-steward-settings
title: "A group allows or forbids members' own values of the steward's settings"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [gap]
discovered_on: 2026-12-19
discovered_by: "Steward request 01a27cc1-6a21-72aa-b14b-cdf3a0253245, 2026-12-18"
trigger: "When the kernel's unified settings system lands, with member_settings_take_precedence"
concerns: [repository-structure]
related_records:
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# A group allows or forbids members' own values of the steward's settings

## What

A steward setting a member may choose for themselves, starting with `other.manual_compaction` (`registry:steward-configuration-options`), can differ per member only where the group allows it. The group's setting `member_settings_take_precedence` would allow or forbid member differences; where it forbids them, the group's value holds for everyone.

## Why It Matters

Today a member's own value always wins, as the kernel's reader resolves it (the kernel's `guideline:configuration` § Group Configuration). A group that wants one behaviour for everyone has no way to say so.

## Context to Resume

- Where it came from: steward request `01a27cc1-6a21-72aa-b14b-cdf3a0253245`. Its ruling: the manual-compaction setting may vary per member, and a group setting allows or forbids member differences. The ruling also places the setting where the group's settings are today until the kernel's unified settings system lands.
- What is built: `other.manual_compaction` takes `refuse`, `save-then-compact` or `compact-without-saving`. The session's member is the one member taking part in its requests. The member's own value is written by `task threads -- manual-compaction` under `members.{member_uuid}` in `group-configuration.yaml`, on the request's side branch (`guideline:threads` § Before Compaction).
- Related: the kernel's `backlog:group-and-personal-settings`, which classes settings as group, personal or delegable.
- **Defined target:** `member_settings_take_precedence` read from the unified settings system. The steward's reader honours a member's own value only where the group allows it, and `task threads -- manual-compaction` refuses a member's value where the group forbids it, saying so in the session.
- **Known gap meanwhile:** a member's own value always wins.

## Intended Shape

The reader change in `configuration/preferences.py`, the refusal in `manual-compaction`, tests for both group settings, and the registry row saying whether member values are allowed.
