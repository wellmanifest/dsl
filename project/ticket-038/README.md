# Ticket 038: Align README status matrix with current tickets and versions (DSL-01)

- **ID**: ticket-038
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-24

## Goal and scope

Scope-Ecosystem task `wellmanifest/dsl/dsl-01` (F0, P0, seq 006): align
`README.md` with the live repository state, separating `stable`,
`candidate`/`experimental`, and `planned` contracts and pinning every referenced
standard/adoption revision.

Note: `profiles/dsl-manifest.json` currently has two stale `DSL-HASH-001`
digests (`src/dsl_check.py`, `src/dsl_selftest.py`, drifted since `e40317a` /
`ticket-031`), but `profiles/dsl-manifest.json` is reserved by the existing
dirty `integration` worktree `ticket-036--canonical-schema-host`. That worktree
is preserved untouched, and this `governance`-workstream ticket updates only
`README.md` to report the exact live status truthfully.

`SESSION_EXECUTION_AUTHORIZATION`: user requested executing the listed actions
including `wellmanifest/dsl` `DSL-01` on 2026-12-24.

## Acceptance criteria

- [x] AC-01: `README.md` replaces the stale `v0.14.0` / `ticket-001` `WAIT_FOR_APPROVAL` text with current governance (`wellmanifest/new-project` `0.20.162`), package version (`0.1.0-dev`), profile manifest (`0.2.0-dev`, `experimental`), and latest ticket (`ticket-037`).
- [x] AC-02: A status matrix clearly separates `stable` (merged core/tooling), `candidate` / `experimental` (profiles manifest, unmerged worktrees), and `planned` (unimplemented roadmap items) with exact pinned revisions.
- [x] AC-03: The stale `DSL-HASH-001` finding on `src/dsl_check.py` and `src/dsl_selftest.py` and the `ticket-036` ownership block on `profiles/dsl-manifest.json` are documented without silencing or bypassing any gate.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 40/100 |
| Complexity | M |
| Estimated effort | 40 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
