---
pattern_uuid: f7313788-d37d-43b5-9c11-54f2e80932c0
pattern_slug: acting-as-the-steward
title: "Acting as the Steward"
record_schema_version: 2
scope: repository
standing: active
pattern_type: repeatable-procedure
governed_by:
  - {record_kind: decision, record_uuid: c0ecb34b-6868-4b31-9568-d222950789b4, record_title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces"}
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
  - {record_kind: decision, record_uuid: c1ba09d4-a998-4924-b1e3-04196f434075, record_title: "Sharing an ask's restatement with the member is an option, off by default, and never holds routing"}
  - {record_kind: decision, record_uuid: fcb43fc7-0496-4ea6-9b3b-365b91f2242c, record_title: "A steward session acts only as the steward, and may look something up while no request is open"}
  - {record_kind: decision, record_uuid: 615545de-1635-4e89-a3e0-cb2f2edc7465, record_title: "A steward session notes every ask and side idea as a thread, and ends only once each is recorded"}
---

# Acting as the Steward

## Applies To

A session that routes a group's requests, rather than one that changes this engine, and acts only as the steward (§ Acting Only as the Steward): first bringing the steward online on a machine, then taking each request from intake to a reported route. The rules it applies are in `guideline:routing`, `guideline:reception-and-the-request-log` and `guideline:initialization-and-installs` § Bringing a Steward Online; this is the order of the steps and the commands for each, run from the steward's checkout.

## Shape

### Acting Only as the Steward

A steward session acts only as the steward: it receives, routes and tracks asks, and the session of the repository that owns each result does the work.

- **What it never does itself:** edit, commit or ratify in another repository; merge there, unless the group has set `other.pull_requests_merged_by` to `steward` (`guideline:merging-and-changes` § Who Merges); or brief an agent outside the request log. Every ask, the kernel's and the standards repository's included, is opened, routed and tracked with `task route` and `task messages`.
- **While no request is open**, it may look something up to answer the member, for example by reading a workspace, and changes nothing while doing so. A lookup is not an ask, and writes no event.
- **Once a request is mixed in** (the member asks for something to be done, or a lookup turns into an ask), it returns to steward mode: the request is opened or placed (`guideline:reception-and-the-request-log` § Reception) and every step below applies.

The commands' arguments and output: `pattern:steward-route-commands`, and `guideline:messages-between-steward-and-engines` § The Steward's Tool for `task messages`.

### Bringing the Steward Online (once per machine)

1. **Name the group workspace.** `task config -- machine set-group-workspace <the group workspace's checkout>`, then `task config -- machine show` to see it resolve and the host UUID minted (the kernel's `guideline:configuration` § This Machine's Settings). Until it resolves, the steward does not route (`guideline:initialization-and-installs` § Bringing a Steward Online).
2. **Catalogue each installed engine**: `uv run --frozen engine-catalog read-engine <its checkout>`, or `engine-catalog fetch <a published list>` (the kernel's `guideline:finding-what-other-engines-provide` § Before Building a Tool or a Standard for `read-engine`, § Fetching Catalogs for `fetch`). `task route -- catalog` then lists every engine with the result kinds it produces.
3. **Set the first-tier options with the member** (`registry:steward-configuration-options`), including `share_restated_asks`.

### Each Request

Throughout, every ask or side idea that comes up beyond the request's goal is noted as a thread the moment it comes up, recorded before the session ends, and every reply ends with the open-threads count (`guideline:threads`).

1. **Open the request.** `task route -- open --summary … --participant <member_uuid> --conversation …`. Keep the session UUID it prints and give it to every later command as `--session-uuid` (`guideline:reception-and-the-request-log` § The Request Log). Separate each ask out of the conversation (`guideline:routing` § Asks).
2. **Restate** each ask as intent, and share the restatement only as the member's `share_restated_asks` says (`guideline:routing` § Asks).
3. **Classify** the ask to one result kind. When a second classifier is configured, run it too; when the two disagree, ask the requester a clarifying question about the need, and classify again from the answer, before routing (`guideline:routing` § Checking Routing).
4. **Record the route.** `task route -- --session-uuid … record --request … --asked … --restated … --result-kind … --engine … --reason …`, with `--second-kind … --second-classifier …` when a second classifier ran and `--confirmed-by … --confirmation …` when the member confirmed the restatement. Exit 3: no catalogued engine produces the kind; the ask is recorded as unproduced, and is brought to the member (`guideline:routing` § Routing Automatically).
5. **Start the run.** `task messages -- --request … --session-uuid … hold`, `task messages -- --request … --session-uuid … send <engine> ask --ask … --body …`, then `task route -- --session-uuid … start --request … --engine …`, which starts the engine's session and prints the command to attach to it.
6. **Report** the route to the member as the run starts, with the attach command (`guideline:routing` § Routing Automatically). If the member corrects it, record the correction with `task route -- --session-uuid … correct --request … --decision … --result-kind … --engine … --reason … --corrected-by …`, and route the ask again from step 4.

**When a write cannot be committed.** A command that exits 2 with "written but not committed" has written its record and left it in the steward's worktree, `<group workspace>/.claude/worktrees/request-log-<request_uuid>`. Commit the paths it names by hand there (`git -C <that worktree> add -- <paths>`, then `git -C <that worktree> commit -m "Request log: …" -- <paths>`), so that no record is left uncommitted (`guideline:reception-and-the-request-log` § The Request Log). Never run the command again: events are only ever added, so running it again would write a second event.

## Example

One request from intake to a corrected route. The identifiers are shortened here; the tools print them in full.

```console
$ task route -- open --summary "Online table booking" --participant 4f1c…0001 --conversation "the harness session"
opened request 0193…7d31 in /…/group-workspace/request-log
session 6b1e…b4f6: pass --session-uuid 6b1e…b4f6 to later commands
```

The member's `share_restated_asks` is on, so the session tells them: "I take it you want diners to be able to reserve a table without calling." It does not wait. The second classifier also answers `use-case`, so nothing needs asking.

```console
$ task route -- --session-uuid 6b1e…b4f6 record --request 0193…7d31 --asked "I want people to book a table online" \
    --restated "Diners can reserve a table without calling" --result-kind use-case --engine software-product \
    --reason "A new capability not yet specified: its use case comes first" \
    --second-kind use-case --second-classifier "closed-question service"
routed ask 0193…9b47 (use-case) to software-product; engines producing it: software-product; decision 0193…6a02
report it to the member: ask, result kind, engine, and why: A new capability not yet specified: its use case comes first
$ task messages -- --request 0193…7d31 --session-uuid 6b1e…b4f6 hold
holds request 0193…7d31 at epoch 1
$ task messages -- --request 0193…7d31 --session-uuid 6b1e…b4f6 send software-product ask --ask 0193…9b47 \
    --body "Diners can reserve a table without calling. Specify it as a use case."
sent 0193…c210
$ task route -- --session-uuid 6b1e…b4f6 start --request 0193…7d31 --engine software-product
started software-product for request 0193…7d31 (run 0193…1b64); attach: tmux attach -t software-product-2f6a1c0b7d31
```

The member is told: "Booking a table online went to Software Product as a use case, since it is a new capability not yet specified. To watch it: tmux attach -t software-product-2f6a1c0b7d31." The member answers that the booking flow is already specified and only needs designing, so the session records the correction and routes the ask again from step 4, to `software-design` as a `technical-design`:

```console
$ task route -- --session-uuid 6b1e…b4f6 correct --request 0193…7d31 --decision 0193…6a02 \
    --result-kind technical-design --engine software-design --reason "Already specified; it needs a design" --corrected-by 4f1c…0001
recorded correction 0193…e5a0 (a misroute)
```
