# Ticket 033: Document how another DSL adopts the validation-layer contract

- **ID**: ticket-033
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-13

## Goal and scope

The contract (#49), its CLI (#50), the code audit (#51) and the CI gate (#52) are on
`main`. What is missing is the page another DSL owner reads first: **which layers to
prove, how a rule is written, how the proof is itself proven, and what adoption
cost us.**

`docs/VALIDATION_LAYERS_ADOPTION.md` gives that, in the order an adopter needs it:

1. a table of the seven layers with the evidence each one needs, and the rule that a
   layer you cannot prove is *removed*, not silently skipped;
2. one complete rule, with the three properties that make it real (executable
   remediation, inline fixtures, pure checker);
3. the closed-registry and executed-fixture invariants worth copying verbatim;
4. the mutation suite as a table — every corruption and the code it must raise;
5. the two-way code audit and why debt is declared rather than tolerated;
6. wiring as a gate through an existing required job, not a test detail;
7. what adoption actually cost here: path ownership first, artefact budget, a rule
   whose first version was wrong, and the merge-commit hook exemption;
8. the limits: no domain semantics, no authority, no LLM in the decision.

## Acceptance criteria

- [x] AC-01: The page names only codes the contract really emits, so it cannot drift
      into examples that do not exist.
- [x] AC-02: Every section points at the normative artefact it describes
      (`spec/VALIDATION_LAYERS.md`, `spec/validation-layers.json`,
      `schemas/validation-layers.v1.json`).
- [x] AC-03: The adoption order starts with path ownership, because a finding whose
      remediation has no owner is unfixable.
- [x] AC-04: No code, schema or checker changes; the contract still passes.

## Evidence

- `python3 src/dsl_check.py layers --audit` → `DSL-PASS` on the same revision.
- The document references `DSL-COVERAGE-002`, `DSL-REF-002`, `DSL-FIELDS-001` and
  friends — all registered rules of the committed registry.

## Why documentation is the material change

The standard's leverage is that someone else can adopt it without asking us. Without
this page, adoption means reading `src/dsl_layers.py` and reconstructing the intent
from code, which is exactly the state this repository is trying to leave behind.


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
