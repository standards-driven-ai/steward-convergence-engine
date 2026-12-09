---
pattern_uuid: f7313788-d37d-43b5-9c11-54f2e80932c0
pattern_slug: acting-as-the-steward
title: "Acting as the Steward"
record_schema_version: 1
scope: repository
standing: active
pattern_type: repeatable-procedure
related_records:
  - {record_kind: decision, record_uuid: c0ecb34b-6868-4b31-9568-d222950789b4, record_title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces"}
  - {record_kind: decision, record_uuid: 4e85d33c-1c21-4b49-b40f-9260b965ba5f, record_title: "Reception places every inbound message in a request before any session works on it"}
  - {record_kind: decision, record_uuid: 72ed89d3-23a7-4520-84d5-5ce9acd0ee91, record_title: "The steward routes automatically from the first and reports each route so it can be corrected"}
  - {record_kind: decision, record_uuid: c1ba09d4-a998-4924-b1e3-04196f434075, record_title: "Sharing an ask's restatement with the member is an option, off by default, and never holds routing"}
---

# Acting as the Steward

## Applies To

A session that routes a group's requests, rather than one that changes this engine: first bringing the steward online on a machine, then taking each request from intake to a reported route. The rules it applies are in `guideline:routing`, `guideline:reception-and-the-request-log` and `guideline:initialization-and-installs` § Bringing a Steward Online; this is the order of the steps and the commands for each, run from the steward's checkout.

## Shape

### Bringing the Steward Online (once per machine)

1. **Name the group workspace.** `task route -- workspace set-group <the group workspace's checkout>` lists it in this machine's workspace directory if it is not there, and names it in the steward's machine setting by its `workspace_uuid`. `task route -- workspace show` prints the workspace, where it was named, and its request log. Until it resolves, `steward-route` refuses to route. `STEWARD_GROUP_WORKSPACE_UUID` overrides the setting for one session.
2. **Catalogue each installed engine.** `uv run --frozen engine-catalog read-engine <its checkout>`, or `engine-catalog fetch <catalog>`. `task route -- catalog` then lists every engine with the result kinds it produces.
3. **Set the first-tier options with the member** (`registry:steward-configuration-options`), including whether each ask's restatement is shared with them (`share_restated_asks`, off by default).

### Each Request

1. **Intake.** Open the request: `task route -- --session-id <id> open --summary … --participant <member_uuid> --conversation …`. Separate each ask out of the conversation, one result kind each.
2. **Restate.** Restate each ask as intent. When the member's `share_restated_asks` is on, share the restatement with them in their own words; never wait for a reply to route.
3. **Route.** Classify the ask to a result kind, choose the engine that produces it, and record the decision: `task route -- --session-id <id> record --request … --asked … --restated … --result-kind … --engine … --reason …`, adding `--confirmed-by … --confirmation …` only when the member confirmed the restatement. Exit 3 means no catalogued engine produces the kind: bring the ask to the member.
4. **Start the run.** `task messages -- --log-root <the request log> --request … --session-id <id> hold`, then `send <engine> ask --ask … --body …`, and start the engine's session with the command `task route -- start-hint --request … --engine …` prints.
5. **Report.** As the run starts, tell the member which ask went to which engine as which result kind, and why. If the member corrects the route, record it with `task route -- --session-id <id> correct --request … --decision … --result-kind … --engine … --reason … --corrected-by …` and route the ask again.

## Example

```
$ task route -- workspace show
group workspace 0e5b9f0c-… (named in ~/.config/convergence-engine/steward.yaml)
  checkout: /…/group-workspace
  request log: /…/group-workspace/request-log
$ task route -- --session-id s1 record --request 01a2… --asked "I want people to book a table online" \
    --restated "Diners can reserve a table without calling" --result-kind use-case --engine software-product \
    --reason "A new capability not yet specified: its use case comes first"
routed ask 01a2… (use-case) to software-product; engines producing it: software-product; decision 01a2…
```

The member is then told: "Booking a table online went to Software Product as a use case, since it is a new capability not yet specified."
