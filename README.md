# Steward convergence engine

Takes what the people of a group need, routes each ask to the engine that rules its result, and tracks it to completion.

> **Status:** starting. Its standards, the Decisions that back them and its backlog are being written; no standards package is signed yet.

## What this is

A convergence engine: standards, guardrails, records and tools that direct AI agents so that independent sessions given the same request reach the same result. This one covers a single discipline, stated above. It is built on the [convergence engine kernel](https://github.com/standards-driven-ai/convergence-engine-kernel), pinned at one commit in `pyproject.toml`, and works on its own: a steward is optional.

## Documentation index

| Need | Go to |
| --- | --- |
| The engine's identity: slug, name, UUID, purpose, ratifier roles | `engine.yaml` |
| How agent sessions work here | `CLAUDE.md` |
| The steward's standards: what a session follows | `guidelines/registry.md` |
| Rulings on how this discipline is practised, and why | `decisions/registry.md` |
| This engine's vocabularies | `registries/registry.md` |
| Open ideas, improvements, gaps and debt | `backlog/README.md` |
| Record shapes (copied from the kernel) | `templates/records/` |
| What every record's header holds, and why | The kernel's [`artifact-types/registry.md`](https://github.com/standards-driven-ai/convergence-engine-kernel/blob/9ee3324761b3ba2c1aac9cb47848f4238f87ff20/artifact-types/registry.md) at the pinned commit |
| The terms every engine shares | The kernel's [`registries/terms.md`](https://github.com/standards-driven-ai/convergence-engine-kernel/blob/9ee3324761b3ba2c1aac9cb47848f4238f87ff20/registries/terms.md) |
| What lint checks | `.engine-lint.yaml`; run `task lint` |
| Every task | `task --list` |

## Getting started

1. Install git, [uv](https://docs.astral.sh/uv/) and [Task](https://taskfile.dev/).
2. Run `task install`. It installs the kernel's tools at the pinned commit and a pre-commit hook that runs lint.
3. Open an agent session in the repository; it starts from `CLAUDE.md`.

## License

Apache-2.0 (`LICENSE`); copyright and licensing for every file are declared in `REUSE.toml`.
