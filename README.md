# wellmanifest/dsl

Governed standards, contracts, and conformance guidance for reusable
domain-specific languages and digital-twin profiles.

The repository is intended to make independently developed DSL projects
interoperable without forcing them into one monolithic language. It will define
a small shared kernel, versioned domain profiles, an LLM exchange boundary, and
deterministic checks applied whenever a DSL is created or changed.

## Current status

Active governed repository at package `VERSION` `0.1.0-dev` (baseline commit
`40bdb49f16c06d87e6d2d066e9ff5988d003ad16`, `ticket-037`). The historical
bootstrap ticket [`project/ticket-001`](project/ticket-001/README.md) merged
in PR #1 (`a8b4e7ab8d68e36a4457e5c1fd267e707f0b6852`).

### Status matrix (stable / candidate / planned)

| Area | Status | Version / pinned revision | Evidence / note |
| :--- | :--- | :--- | :--- |
| Governance baseline (`wellmanifest/new-project`) | `stable` | `0.20.162` | [`.governance/manifest.json`](.governance/manifest.json) (adopted in `ticket-026`, `a304de5`). |
| Core DSL standard, schemas & CLI (`spec/`, `schemas/`, `src/dsl_check.py`, validation layers) | `stable` (merged on `main`) | `VERSION` `0.1.0-dev` · `main@40bdb49` | `ticket-001`, `003`, `005`, `006`, `008`, `018`–`027`, `029`–`035`, `037`; see [`TODO.md`](TODO.md) and [`project/TICKETS.md`](project/TICKETS.md). |
| Reusable profiles manifest (`profiles/dsl-manifest.json`) | `candidate` (`experimental`) | `0.2.0-dev` | `dsl_check.py validate` currently reports 2 stale `DSL-HASH-001` digests (`src/dsl_check.py`, `src/dsl_selftest.py`, drifted since `e40317a` / `ticket-031`); refresh is pending reconciliation of dirty worktree `ticket-036--canonical-schema-host`. |
| Pinned `standardsLock` entries in `profiles/dsl-manifest.json` | `candidate` (`experimental`) | `new-project` `0.18.0` (`769183ca`), `poa` `0.1.0` (`8424a7f5`), `code-dsl` `0.1.0-dev` (`6d27f5a9`) | Declared in [`profiles/dsl-manifest.json`](profiles/dsl-manifest.json); note `new-project` lock lags `.governance/manifest.json` (`0.20.162`). |
| Pending open/unmerged tickets (`ticket-007`, `009`, `011`, `028`, `036`) | `candidate` / `planned` | repo HEADs vary | See [`TODO.md`](TODO.md) and [`project/TICKETS.md`](project/TICKETS.md); do not overwrite active/dirty worktrees (`ticket-028`, `ticket-036`). |
| Protected `dsl_check.py gate` required check, updated POA lock, adopter mappings | `planned` | unpinned | Tracked in [`TODO.md`](TODO.md); not yet enabled/pinned. |

## Governance

This repository adopts `wellmanifest/new-project` `0.20.162` (declared in
[`.governance/manifest.json`](.governance/manifest.json); lock digest is
authoritative). Read [`AGENTS.md`](AGENTS.md), the active ticket, and
[`TODO.md`](TODO.md) before changing standards or tooling.

Normative contracts live under `spec/` and `schemas/`. Human guidance lives
under `docs/`, examples under `examples/`, and deterministic conformance
tooling under `src/` and `tests/`.
