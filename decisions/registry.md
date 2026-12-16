---
registry_uuid: 50f2ddfd-4e88-4f1d-98d4-da057db18e93
registry_slug: decisions
title: "Decision Registry"
record_schema_version: 1
standing: active
---

# Decision Registry

This engine's Decisions: rulings on how its discipline is practised. What every engine shares is ruled in the kernel. Create one with `task record -- new decision --slug … --title …`; it is listed here automatically.

| Decision | Title |
| --- | --- |
| `decision:2026-11-23-the-steward-routes-automatically` | The steward routes automatically; nobody carries work between sessions |
| `decision:2026-11-23-asks-are-separated-from-a-conversation-and-routed` | Asks are separated from a conversation and routed one by one |
| `decision:2026-11-27-engines-coordinate-only-through-the-steward` | Engines coordinate only through the steward, and read one another's context through the context tool |
| `decision:2026-11-27-one-pull-request-per-request-per-repository` | One pull request per request per repository, merged by the steward as engines report ready |
| `decision:2026-11-27-squash-merges-are-off-by-default` | Squash merges are off by default, set when the steward is initialized |
| `decision:2026-11-27-bringing-a-steward-online-names-the-group-workspace` | Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces |
| `decision:2026-11-27-installed-version-conflicts-take-a-non-breaking-path` | Installed-version conflicts take a non-breaking upgrade path, or come to the group as options |
| `decision:2026-11-27-the-steward-shares-deprecation-notices` | The steward shares a deprecation notice when an installed engine's release carries one |
| `decision:2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent` | Misroutes are recorded locally by default, and nothing is sent unless the group opts in |
| `decision:2026-11-27-installs-wait-fourteen-days-except-a-first-install` | Releases wait fourteen days before install, except a first install and announced security patches |
| `decision:2026-12-01-a-member-may-sign-each-change-and-a-group-may-opt-out` | A member may sign each Change, and a group may opt out |
| `decision:2026-12-03-messages-pass-through-a-message-queue` | The steward and an engine exchange messages through a message queue; neither reads the other's transcript |
| `decision:2026-12-03-a-message-is-delivered-at-least-once-and-acted-on-once` | A message is delivered at least once and acted on once |
| `decision:2026-12-03-a-wake-carries-identifiers-only` | A wake carries identifiers only, and each harness delivers it its own way |
| `decision:2026-12-03-engine-sessions-run-interactively-in-auto-mode` | Engine sessions run interactively, in auto mode, in a host a person can attach to; nothing runs headless |
| `decision:2026-12-03-the-request-log-is-a-record-of-events` | The request log is a record of events in the group workspace, built to be shared across hosts |
| `decision:2026-12-03-one-steward-session-holds-a-request` | One steward session holds a request at a time, and a repeated effect is harmless |
| `decision:2026-12-03-a-live-session-is-kept-while-its-context-is-useful` | A live session is kept while its context is useful; a successor starts from the record only when nothing would be lost |
| `decision:2026-12-03-reception-places-every-inbound-message` | Reception places every inbound message in a request before any session works on it |
| `decision:2026-12-03-a-channel-supplies-an-identity-assertion` | A channel supplies an identity assertion with an assurance; a voice match is a claim |
| `decision:2026-12-03-the-stewards-name-and-voice-are-one-record` | The steward's name and voice are one record in the group workspace |
| `decision:2026-12-03-audio-and-voice-prints-stay-in-the-listening-system` | Audio and voice prints stay in the listening system |
| `decision:2026-12-03-messages-to-members-follow-a-light-presentation-standard` | The steward's messages to members follow a light presentation standard, unchecked by default |
| `decision:2026-11-24-the-steward-commits-operational-records` | The steward commits its operational records directly |
| `decision:2026-11-25-work-is-queued-by-priority-within-usage-windows` | Work is queued by priority within usage windows, with a cut line the requester can see |
| `decision:2026-11-25-stalls-are-repeats-without-progress-in-three-tiers` | A stall is a step repeating without progress or rounds that learn nothing, judged in three configurable tiers |
| `decision:2026-11-25-the-maintainer-merges-until-merging-is-configured-per-engine` | The maintainer merges for now; after open source each engine may merge its own pull requests |
| `decision:2026-11-23-routing-is-checked-against-a-corpus-and-a-second-classifier` | Routing is checked against a corpus of expected routings and a second classifier, kept on evidence |
| `decision:2026-11-23-the-steward-tracks-efforts-against-goals` | The steward tracks efforts against the group's goals and carries what a person starts to completion |
| `decision:2026-11-23-a-steward-serves-a-group-of-several-people` | A steward serves a group of several people, from major version 1 |
| `decision:2026-11-25-a-change-needed-elsewhere-reaches-its-repository-through-the-steward` | A change needed in another repository reaches it through the steward |
| `decision:2026-12-03-installing-engines-never-leaves-one-unusable` | Installing engines never leaves one unusable, and standards come as defaults or a guided selection |
| `decision:2026-12-09-the-steward-routes-automatically-and-reports-each-route` | The steward routes automatically from the first and reports each route so it can be corrected |
| `decision:2026-12-09-sharing-an-asks-restatement-is-an-option-that-never-holds-routing` | Sharing an ask's restatement with the member is an option, off by default, and never holds routing |
| `decision:2026-12-09-the-request-log-goes-on-a-side-branch-per-request` | The request log goes on a side branch per request, merged with the request's other pull requests |
| `decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded` | A steward session notes every ask and side idea as a thread, and ends only once each is recorded |
| `decision:2026-12-15-a-steward-session-acts-only-as-the-steward` | A steward session acts only as the steward, and may look something up while no request is open |
| `decision:2026-12-15-an-agent-that-merges-a-pull-request-deletes-its-branch-in-the-same-command` | An agent that merges a pull request deletes its branch in the same command |
