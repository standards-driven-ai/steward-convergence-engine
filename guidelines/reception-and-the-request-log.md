---
guideline_uuid: a23e64da-f655-40a5-860d-eab5b14e0b85
guideline_slug: reception-and-the-request-log
title: "Reception and the Request Log"
record_schema_version: 2
standing: active
governed_by:
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
  - {record_kind: decision, record_uuid: cb9eed39-8f9c-4b21-947c-d1b2dbed7834, record_title: "The request log is a record of events in the group workspace, built to be shared across hosts"}
  - {record_kind: decision, record_uuid: f8f77e32-0e6b-421a-b691-9f9e4dd0c02d, record_title: "The request log goes on a side branch per request, merged with the request's other pull requests"}
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# Reception and the Request Log

How every inbound message from a person is placed in a request, and how the request log records what happens to requests and asks. Read it before changing reception, the request log or the events it holds. Why: the Decisions in `related_records`.

## Reception

- **Reception** is the step that receives every inbound message from a person and **places** it: in a new request, or in an active one. No session works on a message before it is placed.
- Reception handles one member's messages in the order they arrived. A request exists in the log from the moment reception opens it, so a follow-up that arrives seconds later can be placed in it.
- A message placed in a request joins that request's own stream of inbound messages and is read by the request's holder (`guideline:messages-between-steward-and-engines` § Holding a Request). If the holder is not running it is brought back (`guideline:engine-sessions` § Keeping a Live Session). A message never starts a session that lacks the request's context.
- Reception settles a message at the first of these that applies:
  1. **A request for information.** An authorized question the log can answer (what is waiting on me, where does this stand) is answered without routing.
  2. **A binding.** A message in a conversation already tied to a request is a candidate for that request, confirmed by a quick closed question, because conversations drift.
  3. **Association.** Closed questions decide: adds to which of this member's active requests, or new, or unsure.
- **Reception may decide alone** to answer an authorized request for information, to follow a binding the closed question confirms, and to open a new request when the member has no active request that is a candidate.
- **Reception asks the member** before adding to a request with no binding when the closed questions disagree or are unsure, and before anything that would amend or cancel work in flight. The question is about the need, in the member's words.
- **Reception never** authorizes (the tools check grants and assurance, `guideline:channels-identity-and-presentation` § Channels and Identity), amends an ask, or drops a message. A message nobody confirms stays in the log as unplaced, shown to that member until placed.
- **Every placement is announced and can be undone.** A corrected placement is recorded locally, as a misroute is (`guideline:routing` § Misroutes and What Is Sent).
- Sharing an ask's restatement with the member is the member's option, and never holds routing (`guideline:routing` § Asks).
- Until the interface exists, the member speaks to a steward session in the harness, and that session performs reception through the tools: there the first reader is a model, and the closed questions and the announcement are the guard.

## The Request Log

- The **request log** lives in the group workspace named at initialization (`guideline:initialization-and-installs` § Bringing a Steward Online), never in an engine, the kernel or the standards repository.
- It is a **record of events**: one file per event, each with its own time-ordered identifier, added and never edited. Events include a request opened, an ask added or amended, an ask's state changed, a run started or ended, a message placed (§ Reception), a holder changed (`guideline:messages-between-steward-and-engines` § Holding a Request), and a routing decision. Messages and their acknowledgements (`guideline:messages-between-steward-and-engines` § The Message Queue) are part of the same record.
- **Current state is derived** by reading the events, and may be cached locally. It is never the thing of record.
- **States belong to asks**, from the closed list in `registry:ask-states`. A request is active while any ask is in flight and quiet otherwise, since a request is never done (`guideline:routing` § Asks). A configurable way to retire requests quiet for a long time, and to archive old messages to save storage, will follow.
- The steward's program **commits** each event, message and acknowledgement it writes as it is written, and nothing else with it, on the request's side branch `request-log/<request_uuid>`, in its own worktree for that request under the group workspace's `.claude/worktrees/`, which the workspace must git-ignore; the member's checkout is never touched. Hosts writing one request share its branch. Every file it writes is a new path holding a UUID, written once and never edited; the message queue names each file by a UUID minted for it (the kernel's `pattern:engine-message` § Where It Is Kept). A record it cannot commit is reported as an error naming it, never left uncommitted in silence. Engines' own messages are not committed yet (`backlog:who-commits-engines-own-messages`).
- The side branch is the request's own pull request in the group workspace (`guideline:merging-and-changes` § One Pull Request per Request per Repository), merged with the request's other pull requests by whoever its § Who Merges names. Those merge as its § Squash Merging sets; the request log's pull request always merges by a merge commit, squash merging on or off, so every host's history is kept. The request log's own commits, and a host taking in the default branch or another host's commits, are merged, never fast-forwarded, rebased or force-pushed. Until pushing is built, nothing is pushed (`backlog:request-log-commits-reach-the-shared-default-branch`). Standards and settings still go through pull requests.
- **A request's log merged, written again:** once every commit of its side branch is on the default branch, the next event written in that request starts the side branch again from the default branch (the remote-tracking one first, when it holds the merge), and the steward opens a new request-log pull request for it (`decision:2026-12-15-a-steward-session-notes-every-thread-and-ends-only-once-each-is-recorded`).
- **What is true only of one machine stays out of the record**: paths, process and terminal identifiers, a harness's session identifiers. These are kept beside the record, git-ignored, keyed by a host identifier, so a second host adds its own and disturbs nothing.
- A request's entry carries what placing a message needs: a one-line intent summary, its participants, where its conversation is already happening, its open questions and whom each waits on.
- Every event names the host and session that wrote it by identifier, never by path.
- **A steward session's identifier is its `session_uuid`**: a version 4 UUID that `steward-route open` mints and prints, which every later command of that session is given.
- The kinds of event in a request's stream are `registry:request-log-event-kinds`, and their fields `pattern:request-log-event`; `steward-route` writes them (`guideline:routing` § The Routing Tool), and `steward-threads` writes the thread kinds (`guideline:threads`).
