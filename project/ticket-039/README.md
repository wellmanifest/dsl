# Ticket 039: Shared domain profile manifest fixture for pinned validators (DSL-02)

- **ID**: ticket-039
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-24

## Goal and scope

Implement task DSL-02 from the Scope-Ecosystem r5.2 package: one manifest fixture for
a domain profile that selected pinned validators accept, without granting authority.

## Acceptance criteria

- [x] AC-01: The reference validator, the schema and the pinned `ssot` and `pcb` validators
  accept the fixture and refuse altered copies.
- [x] AC-02: The local governance gate passes.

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
| Estimated effort | 58 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
