# Ticket 029: Add a self-validating validation-layer contract with executable fixtures

- **ID**: ticket-029
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-12

## Goal and scope

A grammar rejects text that cannot be parsed; a schema rejects a shape that does
not fit. Neither says whether a document **makes sense**. This ticket names the
layers that close the gap and makes each rule executable, so the specification
validates itself instead of trusting the reader.

`spec/VALIDATION_LAYERS.md` declares seven layers — L0 text, L1 tokens, L2 fields,
L3 references, L4 structure, L5 coverage, L6 authority — and
`spec/validation-layers.json` registers one or more rules per layer against the
closed schema `schemas/validation-layers.v1.json`.

Every rule carries a stable code, one falsifiable `proves` sentence, one
**actionable** `remediation`, a deterministic `checker` in `src/dsl_layers.py`,
and two fixtures. `src/dsl_layers.py` then *executes* those fixtures: `accept` must
produce no finding, `reject` must produce exactly that rule's code. A rule that
stops detecting, or a fixture that stops failing, breaks the contract instead of
silently disappearing.

## Acceptance criteria

- [x] AC-01: The seven layers are declared once, in order, and each carries at
      least one rule (L5 enforced on the registry itself).
- [x] AC-02: Every rule declares only its six closed fields; unknown fields,
      unknown checkers, duplicate or malformed codes and reused fixtures are
      rejected (L1/L2/L3 on the registry).
- [x] AC-03: Every rule is executed against `accept` and `reject` fixtures;
      `DSL-FIXTURE-001` names the rule, the fixture and the codes that fired.
- [x] AC-04: L4 proves a real structural property — the graph is acyclic and every
      node is reachable — not just a field check.
- [x] AC-05: `src/dsl_selftest.py` mutates the registry (emptied layer, reused
      fixture, dangling fixture, unknown checker, undeclared field, reordered
      layers) and requires each mutation to be rejected.

## Evidence

- `python3 src/dsl_check.py self-test` → `SELFTEST PASS: ... validation-layer cases`
- `ruff check` / `ruff format --check` on `src/dsl_layers.py` and
  `src/dsl_selftest.py` → clean
- `jsonschema.validate(spec/validation-layers.json, schemas/validation-layers.v1.json)`
  → the committed registry conforms to its own closed schema
- Reachability initially failed on a correctly ordered chain while it traversed
  dependencies forward; the fix walks the reverse (consumer) edges, and the
  `chain.json` fixture now guards that direction permanently.

## Out of scope

Touching `src/dsl_check.py` (its `layers` subcommand lands in a follow-up, because
ticket-027 currently owns that file) and any domain grammar: each DSL keeps its own
semantics and points at this registry for the shared layers.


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
