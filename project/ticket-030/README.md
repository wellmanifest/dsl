# Ticket 030: Expose the layer contract as a dsl_check subcommand

- **ID**: ticket-030
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-12

## Goal and scope

`src/dsl_layers.py` proved the layer contract, but only `self-test` could reach
it. An operator diagnosing a failure — or a CI job that wants a dedicated check —
needs the same answer from the CLI. A contract reachable only from a test suite
is half-wired.

- `src/dsl_check.py`: new `layers` subcommand (`--root`, `--format text|json`) that
  calls `check_layers()` and returns its status, reusing the existing report
  renderer so text and JSON stay identical to every other command.
- `src/dsl_layers.py`: `layer_cli_cases()` runs the **real** command through a
  subprocess and requires `status: passed`, so the CLI path is proven rather than
  assumed.
- `src/dsl_selftest.py`: the new case joins the existing self-test, which CI already
  runs — no workflow change, and therefore no scope overlap with the
  infrastructure workstream that owns `.github/workflows/ci.yml`.

## Acceptance criteria

- [x] AC-01: `python3 src/dsl_check.py layers` prints `DSL-PASS: passed (0 errors)`
      and exits 0 on the committed registry.
- [x] AC-02: `--format json` emits the same `wellmanifest.dsl/check-result/v1`
      envelope as the other commands.
- [x] AC-03: The self-test fails if the CLI stops reporting `passed`
      (`layer_cli_cases`).
- [x] AC-04: A broken registry makes the command exit non-zero, because it renders
      the same `Report.failed` status.

## Evidence

- `python3 src/dsl_check.py layers` → `DSL-PASS: passed (0 errors)`
- `python3 src/dsl_check.py layers --format json` → `{"findings": [], "schema":
  "wellmanifest.dsl/check-result/v1", "status": "passed"}`
- `python3 src/dsl_check.py self-test` → `SELFTEST PASS: ... validation-layer cases`
- `ruff check` / `ruff format --check` → clean

## Why a separate ticket

The layer contract landed as #49 (ticket-029) and is already on `main`. Extending
it with a CLI surface is a new observable interface, so it carries its own bounded
intent instead of reopening a closed ticket.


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
| Estimated effort | 50 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
