# Verification: ticket-046

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_dockuri_manifest.py -v`: `Ran 2 tests ... OK` (zero skips).
- `PYTHONDONTWRITEBYTECODE=1 pytest -q`: `22 passed, 16 subtests passed in 2.32s`.
- `ruff check tests/test_dockuri_manifest.py`: `All checks passed!`.
- CoTutorial `04be0a6` `_classify_output_schema` over `profiles/dockuri.json`: `7` operations, `nonClosed: []`.
- `PYTHONDONTWRITEBYTECODE=1 ./project/governance-check.sh`: `GOV-PASS: passed (0 errors, 0 warnings)`.
- Authority invariants preserved: `authority: "catalog_only_no_execution_grant"`, `grants_execution_authority: false`, zero edits under `src/`.
