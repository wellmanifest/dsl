# Ticket 032: Run the layer audit in CI so the contract gates every pull request

- **ID**: ticket-032
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-12

## Goal and scope

The layer contract is on `main` (#49) and reaches the CLI (#50), but CI never runs
it as a gate: `self-test` happens to call `check_layers` internally, so a failing
contract surfaces as a confusing self-test message instead of its own named step.
Worse, nothing stops the next change from dropping that indirect call.

- `.github/workflows/ci.yml`: one step in the `test` job (host) runs
  `python3 src/dsl_check.py layers --audit`, and the networkless Docker run repeats it.
- No new job, no ruleset change: `test` is already a required status check on
  `main`, so the contract becomes a required gate the moment this lands.

## Acceptance criteria

- [x] AC-01: The `test` job fails when `src/dsl_check.py layers` reports an error.
- [x] AC-02: The same command runs inside the networkless container, so the
      contract cannot depend on the host.
- [x] AC-03: No workflow job is added or renamed, so `main`'s required checks stay
      valid (`test`, `windows-governance`).

## Evidence

- `python3 src/dsl_check.py layers` → `DSL-PASS: passed (0 errors)` locally on the
  same revision.
- `.github/workflows/ci.yml` parses (`yaml.safe_load`), jobs: `test`,
  `windows-governance`.

## Dependency

The `--audit` flag comes from #51 (merged as `e40317a`), so this branch is rebased on
top of it: emitting a code without a rule, or keeping a debt entry the code no
longer owes, now fails the required `test` check.


## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
