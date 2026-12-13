# Ticket 034: Let a language declare only the layers it can prove

- **ID**: ticket-034
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

The schema demanded **all seven layers**, and every one of them had to carry a rule.
That made the contract adoptable only by a language rich enough to prove seven
different properties — and the very first real adopter (`code-dsl`) has three codes:
`CODE-SYNTAX-001`, `CODE-SEMANTIC-001`, `CODE-BOUNDARY-001`. Filling L0–L6 there
would mean writing four empty layers, which is precisely the ceremony this contract
exists to remove.

- `schemas/validation-layers.v1.json`: `layers` becomes `minItems: 1`,
  `maxItems: 7`; `audit.missingLayers` maps an undeclared layer to a stated reason.
- `src/dsl_layers.py`: declared layers must be members of L0–L6, unique, in canonical
  order; every undeclared layer needs a reason of real length, otherwise
  `DSL-COVERAGE-003`. `audit` accepts `declaredUnregistered` and `missingLayers`.
- `spec/validation-layers.json`: new L5 rule `DSL-COVERAGE-003` with inline fixtures
  (all seven declared → accept; only two declared without reasons → reject).
- `src/dsl_layer_selftest.py`: two new mutations — a removed layer without a reason
  must fail, and the same registry with a reason must pass.
- `spec/VALIDATION_LAYERS.md` and `docs/VALIDATION_LAYERS_ADOPTION.md`: the rule
  changes from "declare all seven" to "declare what you can prove, and say why not
  for the rest", including the adopter that forced the change.

## Acceptance criteria

- [x] AC-01: A registry with three layers and four stated reasons validates.
- [x] AC-02: A registry that omits a layer without a reason fails with
      `DSL-COVERAGE-003`.
- [x] AC-03: Out-of-order, duplicated or unknown layer ids still fail with
      `DSL-COVERAGE-001`.
- [x] AC-04: The committed registry (all seven) keeps passing untouched, and the code
      audit stays clean (`unexpected=0`).

## Evidence

- `python3 src/dsl_check.py layers --audit` → `DSL-PASS` and
  `emitted=37 registered=10 declaredDebt=4 unexpected=0 unresolved=0 unemittedRules=0`.
- `python3 src/dsl_check.py self-test` → `SELFTEST PASS: ... validation-layer cases`.
- `ruff check` / `ruff format --check` on `src/*.py` → clean.

## Why this is a correction, not a feature

A standard that cannot be adopted by the language it was written for is a bug in the
standard. Found by attempting the first real adoption, not by reading the schema.


## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 68/100 |
| Complexity | L |
| Estimated effort | 78 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
