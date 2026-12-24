# Ticket 040: Move schema identifiers to wellmanifest.com

- **ID**: ticket-040
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-24

## Goal and scope

`wellmanifest.dev` does not respond. Move the maintained schema identifiers to
`wellmanifest.com` and refresh the outdated digests in `profiles/dsl-manifest.json`.

This continues ticket-036 of a stopped `agent:codex` session. The owner approved the
takeover on 2026-12-24.

## Acceptance criteria

- [x] AC-01: The contract tests pass and `dsl_check.py validate` accepts the manifest.
- [x] AC-02: The local governance gate passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 80/100 |
| Complexity | L |
| Estimated effort | 156 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
