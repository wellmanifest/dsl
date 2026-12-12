# Ticket 031: Audit emitted finding codes against the layer registry

- **ID**: ticket-031
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-12

## Goal and scope

The contract required *every rule to have a code*. It never asked the opposite
question: **does every emitted code have a rule?** It did not — `dsl_layers.py`
emitted four codes (`DSL-FIXTURE-001`, `DSL-REF-002`, `DSL-SCHEMA-001`,
`DSL-TOKEN-002`) that no rule declared. A vocabulary with undocumented members is
exactly the "silent gap" this contract exists to remove.

## Change

- `src/dsl_codes.py`: reads `DSL-*-NNN` literals from `src/*.py`, maps each code to
  its emitters, and compares that set with the registered rules in both directions.
  `check_code_coverage` proves the rule on plain data (L5, `DSL-COVERAGE-002`).
- `spec/validation-layers.json`: new rule `DSL-COVERAGE-002` with inline fixtures,
  plus `audit.declaredUnregistered` — the closed list of codes the layer module
  emits without a rule. The list is **enforced in both directions**: a new
  undeclared code fails, and a debt entry that no longer exists also fails.
- `src/dsl_check.py`: `layers --audit` prints the counts (text) or attaches the
  full `audit` object to the existing JSON envelope.
- `src/dsl_layer_selftest.py`: the layer self-tests moved out of `dsl_layers.py` so
  no module crosses the repository's 500-line limit; the CLI case moved with them.
- `src/dsl_layers.py`: keeps rules and registry validation, imports the audit.

## Acceptance criteria

- [x] AC-01: `python3 src/dsl_check.py layers --audit` reports
      `emitted=36 registered=9 declaredDebt=4 unexpected=0 unresolved=0`.
- [x] AC-02: Removing the declaration (`audit.declaredUnregistered: []`) fails the
      gate with `DSL-COVERAGE-002`; so does declaring debt that no longer exists.
- [x] AC-03: Every registered rule is emitted somewhere (`unemittedRules=0`), so no
      rule is documentation only.
- [x] AC-04: No `src/*.py` file exceeds 500 lines (self-test guard).

## Evidence

- `python3 src/dsl_check.py layers --audit` → `DSL-PASS: passed (0 errors)` +
  the audit line above.
- `python3 src/dsl_check.py self-test` → `SELFTEST PASS: ... validation-layer cases`
  (now including the two new mutation cases: undeclared code, stale debt).
- `ruff check` / `ruff format --check` on `src/*.py` → clean.

## Why a separate ticket

The contract (#49) and its CLI (#50) are merged. This adds a new audit surface and
a new registry field, so it carries its own bounded intent instead of reopening a
closed ticket.


## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 57 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
