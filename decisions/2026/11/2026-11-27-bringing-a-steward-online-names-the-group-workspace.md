---
decision_uuid: c0ecb34b-6868-4b31-9568-d222950789b4
decision_slug: 2026-11-27-bringing-a-steward-online-names-the-group-workspace
title: "Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces"
record_schema_version: 1
scope: repository
decided_on: 2026-11-27
concerns: [repository-structure]
ratified: {member_uuid: d34b098e-07cd-4331-9010-6bf509f0f0dc, capability: ratify-decision, ratified_on: 2026-12-08, stated_at: "2026-12-08T22:11:32Z"}
---

# Bringing a steward online names the workspace that holds members, grants, opt-ins and the directory of workspaces

## Challenge Statement

A steward needs to know who its members are, what each may do, what each has opted in to, and where the group's workspaces are. The kernel's Decisions "Ratification is one mark, backed by a member's grant of a capability" (decision_uuid 3ffb5d9b-06a0-4e23-a55a-afc511061d7f) and "A record may reference a record in another workspace" (decision_uuid 10852014-be03-46ea-a24b-6b36679cad0d) define what is held; nothing yet says where a steward finds it, when it is set, or what a new group is asked when the steward first comes online. A steward also has many configuration options, and showing every one of them at the start would bury the few choices that decide how much a member reads and signs.

## Decision

Bringing a steward online names one workspace that holds the group's members, grants, member configuration and the directory of workspaces; the steward does not route until it is named. Initialization asks for the first tier of options, applies defaults for the rest, and prepares each clone's changed-path filters; the workspace may be renamed by a member with the capability, and may delegate.

The rules: `guideline:initialization-and-installs` § Bringing a Steward Online; the option tiers: the kernel's `registry:configuration-option-tiers`; the steward's own options: `registry:steward-configuration-options`.

## Rationale

Authority over who belongs to a group and what each member may do belongs to the group, in a place the group already controls. Naming the location at initialization keeps it there, rather than the steward creating a repository of its own and putting authority somewhere nobody chose. Because a group's arrangements change, the location can be moved later by a member holding the capability, and because organizations nest, the named workspace can delegate to groups within its own bounds.

Putting members, grants, opt-ins and the directory of workspaces in the same workspace gives member configuration a single home. A steward that tracks the directory of workspaces centrally is better than each workspace declaring the others it may reference, which would force every workspace to change whenever any one did. The cost is one more question before routing begins, which is small beside the alternative of a home the group did not choose.

Tiering the options keeps initialization short without hiding anything. The first tier holds the choices that decide how much a member reads and signs, so those are the member's own and not a default's; the rest have sensible defaults and are pointed to; advanced options are listed for those who want them. Showing every option at the start would make a new member wade through choices most will never need.

**When to revisit:** if delegation needs more than one named workspace per steward; when presets are offered (a member starting from a preset that sets every option, so initialization asks nothing it already answers).

## Options Considered

### Name one workspace at initialization (chosen)

The member names the workspace that holds members, grants, opt-ins and the directory of workspaces; the steward routes only once it is named.

**Advantages**

- The group chooses where authority lives, in a workspace it already controls.
- One home for member configuration, including opt-ins and the directory of workspaces.
- The location can move later and can delegate within an organization.

**Disadvantages**

- A first-time user must answer one more question before routing begins.

### The steward creates a group repository

The steward makes a new repository of its own for members and grants.

**Advantages**

- Nothing to answer at initialization.

**Disadvantages**

- Puts authority somewhere the group did not choose.
- Gives the group a second home for authority beside the one it already keeps.

### Each workspace declares the workspaces it may reference

No central directory; each workspace lists the others.

**Advantages**

- No steward needed to know where workspaces are.

**Disadvantages**

- Every workspace must change whenever any workspace is added, moved or removed.

### Show every option at initialization

The interview walks through all configuration options.

**Advantages**

- Nothing is left at a default the member never saw.

**Disadvantages**

- A long interview that buries the few choices that matter most under many most members will never need.

## Consequences

- The initialization interview opens by naming this workspace, then asks the review options (including whether to restate the request back), then points to where the other options can be reviewed.
- Every configuration option must declare its tier.
- Ratification by a stated decision needs the kernel's mark to record that the member stated it to the agent, so the member can't later be said to have ratified something they never saw or said. The kernel's ratification design must allow this.
- Presets are deferred: a future option to start from a prepared set of answers.
- Without a steward, one file per machine holds the directory of workspaces instead.

## Authors and Contributors

- **Authors:** `d34b098e-07cd-4331-9010-6bf509f0f0dc`
