# steward-convergence-engine

Takes what the people of a group need, routes each ask to the engine that rules its result, and tracks it to completion.

This engine is built on the convergence engine kernel, pinned at one commit in `pyproject.toml`. It works without a steward: a session here needs nothing outside this repository and the professional.

## First Step in Every Session

1. Work in a git worktree on its own branch, never in the main checkout: `git worktree add .claude/worktrees/<name> -b <branch>`.
2. Run `task install` there if `.venv/` is missing.
3. Read `engine.yaml` and `decisions/registry.md`. Open only the Decisions the task needs.

## Working Agreements

- **What this engine holds.** Its standards (guidelines, patterns, registries, its own record kinds and guardrails, and the tools they call for), the Decisions that back them, and its backlog. Every rule is a standard backed by a Decision.
- **Plan first.** Agree the plan with the professional before editing.
- **No personal data.** No names, contact details, family or home details. Refer to the person this engine serves as "the professional".
- **Records are created by the tools.** `task record -- new decision --slug … --title …` (also `backlog`, `registry`) mints the UUID, fills the template and lists the record in its index. Never type or invent a UUID; `task record -- mint-uuid standing` prints one when a kind has no template yet (`time-ordered` only for records sorted or searched by time).
- **The record header** (the kernel's `artifact-types/registry.md` § The Record Header): the first key is `{kind}_uuid` (version 4 for standing records, version 7 only for records sorted or searched by time); a kind cited in prose also has `{kind}_slug`, the bare value, cited as `kind:slug`; a field named for one kind holds the bare value, and a field citing several kinds holds `{record_kind, record_uuid, record_title, section?}` reference objects, the UUID and title copied from the cited record; `title` is written once and equals the single H1; only the fields on the kind's allow-list. Claude Code's own files (`CLAUDE.md`, `.claude/`) keep their own formats.
- **Reference, don't restate.** Every fact has one home; cite it as `kind:slug` rather than copying it.
- **Commit as you go**, on the branch. The pre-commit hook runs lint, ruff and ty (`task pre-commit`). A pull request is the review gate.
- **Run uv through `task`, or from the repository root.** uv's cache lives in `.uv-cache/` (git-ignored) so git applies this tree's configuration when uv fetches the pinned kernel. Python is 3.14 (`.python-version`), whatever the machine's global pin.
- **Sign-off.** The `standards-maintainer` role signs Decisions here (`engine.yaml`, `ratifier_roles`). Before asking for a proposal to be ratified, run `procedure:consideration` (the kernel's `guideline:consideration`). A record is signed only with `task record -- ratify …`, which writes its ratification mark: when the approval was stated (`stated_at`, UTC) and the member who gave it (`member_uuid`), never a quote or a session (the kernel's `guideline:members-and-grants`).

## Acting as the Steward

A session that routes the group's requests, rather than changing this engine, follows `pattern:acting-as-the-steward` (`patterns/repeatable-procedure/acting-as-the-steward.md`). It acts only as the steward (its § Acting Only as the Steward): it never edits, commits, ratifies or merges in another repository itself; while no request is open it may look something up, and once a request is mixed in it returns to steward mode. It notes every side ask or idea as a thread and ends no session with one only noted (`guideline:threads`).

## Where a Change Belongs

The kernel's routing guidance: `guideline:repository-routing`, at the pinned commit: https://github.com/standards-driven-ai/convergence-engine-kernel/blob/f7da9c836889c1ef3aed1e5a6fc6c29a73c87d3e/guidelines/repository-routing.md

| Repository | Owns |
| --- | --- |
| This one, `steward-convergence-engine` | This discipline's own standards, Decisions, registries and backlog, its own tools (named `steward-…`), and routing: which engine a request goes to |
| `convergence-engine-kernel` | The record header, the shared definitions, the `engine-` tools and the scaffold |
| `convergence-engine-standards` | The official standards shared between engines |
| A workspace | A person's or group's own content |

- **Personal data never goes in an engine, the kernel or the standards repository.**
- **A change another repository owns** is made in that repository, in its own worktree, on its own branch and pull request. Never copy it here. Each pull request links the other.
- **Push** each branch to its own repository's `origin` once its checks pass, and open a pull request (a draft while work continues). Never merge: the professional merges.
- **A kernel change this engine needs** reaches it by moving the kernel pin. Before the kernel pull request merges, the pin may point at its unmerged commit only while this engine's pull request stays a draft, the two pull requests link each other, and the kernel pull request is merged with a merge commit; after that merge, move the pin to the merged commit if needed, and only then take this pull request out of draft.

## Navigation

| Need | Go to |
| --- | --- |
| Identity and purpose | `engine.yaml` |
| Decisions | `decisions/registry.md` |
| Vocabularies (the kernel's are read at its pinned commit) | `registries/registry.md` |
| Procedures and shapes | `patterns/registry.md` |
| Open items | `backlog/` |
| Record templates (copied from the kernel) | `templates/records/` |
| Lint configuration | `.engine-lint.yaml` |
| Tasks | `Taskfile.yml` (`task --list`) |
| Record kinds, the header and the shared terms | The kernel at the pinned commit: https://github.com/standards-driven-ai/convergence-engine-kernel/tree/f7da9c836889c1ef3aed1e5a6fc6c29a73c87d3e |
