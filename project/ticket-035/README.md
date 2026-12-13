# Ticket 035: Allow non-DSL code prefixes and critical severity in validation-layers schema

- **ID**: ticket-035
- **Owner**: tom
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION: User authorized fixing the two upstream defects discovered during `wellmanifest/code-dsl` adoption of `validation-layers.v1.json`.

Fix the two adopter blockers in `schemas/validation-layers.v1.json` and `src/dsl_layers.py`:
- Replace the hardcoded `^DSL-` prefix in `$defs.rule.properties.id.pattern` and `properties.audit.properties.declaredUnregistered.items.pattern` with `^[A-Z][A-Z0-9]*-[A-Z]+(-[A-Z]+)?-[0-9]{3}$` so adopters keep their own finding-code prefix (`CODE-*`, `POLICY-*`, etc.) while `src/dsl_layers.py` keeps enforcing `DSL-*` locally.
- Add `"critical"` to `$defs.rule.properties.severity.enum` (`["critical", "error", "warning"]`) and `src/dsl_layers.py` `_validate_rule`.
- Add dependency-free regression checks in `src/dsl_layer_selftest.py` and document both properties in `spec/VALIDATION_LAYERS.md` and `docs/VALIDATION_LAYERS_ADOPTION.md`.

## Acceptance criteria

- [x] AC-01: `schemas/validation-layers.v1.json` accepts `CODE-*`, `POLICY-*`, and `DSL-*` rule/debt codes while rejecting lowercase codes.
- [x] AC-02: `schemas/validation-layers.v1.json` and `src/dsl_layers.py` accept `"critical"` severity while rejecting unknown severities with `DSL-SCHEMA-001`.
- [x] AC-03: `dsl_check.py self-test`, `dsl_check.py layers --audit`, `tests/profile_contract_test.py`, `ruff`, and `./project/governance-check.sh --base origin/main` pass with 0 errors.

## Evidence

- `python3 src/dsl_check.py self-test` -> `SELFTEST PASS` (including `critical`, invalid severity, and schema pattern checks).
- `python3 src/dsl_check.py layers --audit` -> `DSL-PASS: passed (0 errors)`, `unexpected=0 unresolved=0 unemittedRules=0`.
- `Draft202012Validator` on `spec/validation-layers.json` and `../code-dsl/spec/validation-layers.json` -> 0 errors on both.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
