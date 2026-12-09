---
decision_uuid: 0860b154-2265-43ef-b890-03c2588c4218
decision_slug: 2026-12-01-a-member-may-sign-each-change-and-a-group-may-opt-out
title: "A member may sign each Change, and a group may opt out"
record_schema_version: 1
scope: repository
decided_on: 2026-12-01
concerns: [change-control]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# A member may sign each Change, and a group may opt out

## Challenge Statement

The kernel's Decision "A guardrail may run only where nobody signs each Change" (decision_uuid 6c5a68c0-c7a3-44f6-9652-26ce39427a7d) lets each repository state whether a person signs each Change (`change_signer`: `person`, the default, or `none`), and runs the hidden-choice guardrail only where nobody does. It left signatures on the Change record itself for later: Change records are a kind planned after the kernel's second build step, and "until Change records carry signatures, the repository's `change_signer` is what says so". Until then a signature belongs to the repository's setting, not to the Change, so nothing records which Change a member actually signed.

Whether signing each Change is worth a member's time is also unknown. Signing everything suits a member who wants to confirm all work while an engine is young, and may stop being worth it once an engine is well developed; other members will want to configure what they approve and in which circumstances. Nothing yet measures what signing catches that the guardrail does not.

## Decision

A Change record may carry the approving member's signature, supported in every repository from the steward's first merge. Signing is on by default and a group may opt out per repository through the kernel's `change_signer` setting; the hidden-choice guardrail runs on every unsigned Change. A 30-day trial compares signing with the guardrail-only mode.

The rules: `guideline:merging-and-changes` § Signing Changes.

## Rationale

The perspective here is that approval is a member's preference, which will differ between members and change over time, so the system has to support signing well and let it be dropped. Confirming everything is a reasonable preference while engines are new; once an engine is well developed and Changes flow through smoothly, signing each one may only cost time. Other members will set what they approve and when. So signing is supported, on by default, and a group may opt out.

Supporting signatures now, rather than waiting until Change records are otherwise built, follows from how little it costs. A signature on the Change says which Change a member approved, which a repository setting cannot. It costs one field in a record the tool already writes, so adding it from the start costs less than adding it to merged Changes later, and deferring it would leave every early Change with no record of who approved it. Requiring signatures always would trap a group that finds them a waste of time; never supporting them would leave nothing to compare the guardrail against and no way to approve a Change a member does want to approve.

The guardrail runs on each unsigned Change, rather than only where the setting says nobody signs, because that follows the kernel Decision's own words: once Change records carry signatures, "it runs on each unsigned Change". It also covers a Change in a signing repository that merges without a signature.

The trial runs the guardrail beside each signed Change because that is the only way to see whether signing catches anything the guardrail misses: a comparison needs both verdicts on the same Changes, and the guardrail-only mode alone would show nothing about what signing adds. Thirty days is long enough to gather a useful comparison, and opting out early stays open if signing proves to be wasted time while Changes flow through smoothly. The guardrail's verdict is recorded and never blocks, so the trial measures the guardrail without changing what merges.

The setting is the kernel's `change_signer`, which names who signs each Change: `person` (a member does) or `none` (nobody does). The steward names no other form.

**When to revisit:** at the end of the 30 days, or when the maintainer opts out; if the guardrail, run beside signatures, catches everything the signers caught.

## Options Considered

### Support signatures on Changes now, signing on by default, opt-out per repository (chosen)

**Advantages**

- Each Change records who approved it.
- Simple to add: one field in a record the tool already writes, cheaper now than retrofitted onto merged Changes.
- A group chooses between signing and the guardrail, and can change its mind without a new record format.
- Supports a member who wants to confirm everything now and drop it once engines mature.

**Disadvantages**

- The kernel's Change record must carry the mark before the steward's first merge.
- During the trial the guardrail also runs on signed Changes, which costs a reviewer per Change.

### Signatures wait until Change records are otherwise built (the kernel's earlier position)

**Advantages**

- No field to add yet.

**Disadvantages**

- Until then nothing records which Change a member signed, only that a repository expects signing.
- Defers something simple to add, so early Changes would have no record of approval.

### Signing always required

**Advantages**

- A person sees every choice.

**Disadvantages**

- A group that finds signing a waste of its time has no way out.
- Fixes one member's current preference for everyone.

### Guardrail only, no signatures

**Advantages**

- Nobody spends time signing.

**Disadvantages**

- Nothing to compare the guardrail against.
- No way to sign a Change a member does want to approve.

## Consequences

- The kernel's Change record kind needs the mark and the per-Change guardrail rule; recorded for the kernel in `backlog/kernel-change-records-carry-signatures-and-paths-files.md`. The steward does not edit the kernel.
- Approval is recorded for each Change, as signature or guardrail verdict (`decision:2026-11-27-one-pull-request-per-request-per-repository`).
- The trial's records are local, like the other measures (`decision:2026-11-27-misroutes-are-recorded-locally-and-nothing-is-sent`).

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
