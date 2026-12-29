# Plan: ticket-046

Close the 5 non-closed `outputSchema` definitions in `profiles/dockuri.json` (`validate_manifest`, `discover_manifests`, `load_registry`, `validate_registry`, `check_layers`) while preserving `authority: "catalog_only_no_execution_grant"`, `grants_execution_authority: false`, and all 7 operation IDs/URIs/`inputSchema` definitions.

Add a recursive `_assert_closed_schema` assertion and live return-shape checks in `tests/test_dockuri_manifest.py` with zero skips and zero changes under `src/`.
