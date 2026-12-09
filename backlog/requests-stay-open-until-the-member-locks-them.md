---
backlog_item_uuid: ee1bed32-a5a9-43bd-8a5e-1ac59d92f6f7
backlog_item_slug: requests-stay-open-until-the-member-locks-them
title: "A request stays open while the member iterates, until the member locks it"
record_schema_version: 1
scope: repository
backlog_item_status: open
categories: [idea]
discovered_on: 2026-12-08
discovered_by: "A steward engine session preparing the launch, 2026-12-08"
trigger: "Members work with the steward through reception rather than with engine sessions directly"
concerns: [session-conduct]
related_records:
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
  - {record_kind: backlog_item, record_uuid: 338cb20b-81c7-4844-a717-1a34bf840a45, record_title: "Placing an inbound message: a new request, or more of an active one"}
---

# A request stays open while the member iterates, until the member locks it

## What

Reception keeps a request open while the member works on it, by voice or text and over any length of time, and the member decides when to lock it and push it through. Once it is locked, anything related starts a new request.

Until the member locks it:

- a message that arrives while the request's pull request is open is offered to the member as part of that request or as a new one, as the member's posture says;
- once the review battery has run on the request's pull request, a related message defaults to a new request.

## Why It Matters

Without it, reception decides alone where a follow-up belongs, and a request that is still being shaped can be pushed through before the member is done with it, or a late addition can land in work that has already been reviewed.

## Context to Resume

- Not built for launch: members work with engine sessions directly, so reception is not yet between them and the work.
- The open questions of the reception consideration are taken up with this item.
- How reception places a message today: `guideline:reception-and-the-request-log` § Reception; deciding between an active request and a new one: `backlog:associating-inbound-messages-with-requests`.
- The member's posture is a kernel concept every engine reads.

## Intended Shape

A lock event in the request log, recorded only on the member's word; reception's placement rules in `guideline:reception-and-the-request-log` extended with the open, locked and battery-run cases; the posture setting that chooses between offering and defaulting while the pull request is open.
