# Ticket 044: Pin DSL-02 manifest digest to source merge

- **ID**: ticket-044
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-29

## Goal and scope

Correct the DSL-02 manifest digest against the merge of #58 and preserve the other two digests. Leave the pinned profile tests untouched.

SESSION_EXECUTION_AUTHORIZATION — the owner requested repair of the reviewed Atlas r6.57 findings. Preserve evidence identity, verifier, status and production hold.

## Acceptance criteria

- [x] AC-01 Verify the exact fixture set and SHA-256 values using the source merge.
- [x] AC-02 Reject changed historical digests and preserve the criterion identity and authority boundary.
- [x] AC-03 Run the relevant tests and the local governance gate.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
