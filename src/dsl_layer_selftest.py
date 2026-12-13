"""Self-test cases for the validation-layer contract.

A contract that cannot detect its own corruption is documentation, not a
gate. These cases mutate the registry, exercise the real CLI, and require
each mutation to be rejected.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from dsl_layers import (
    check_layers,
    load_registry,
    run_code_audit,
    run_rule_fixtures,
    validate_registry,
)


def layer_contract_cases(root: Path, failures: list[str]) -> None:
    """Self-test cases for the layer contract itself: it must fail closed."""
    current = check_layers(root)
    if current.failed:
        codes = sorted({item.code for item in current.findings})
        failures.append(
            f"the committed validation-layer registry fails its own rules: {codes}"
        )
        return

    registry = load_registry(root)

    emptied = json.loads(json.dumps(registry))
    emptied["layers"][4]["rules"] = []
    if not validate_registry(root, emptied).has_code("DSL-COVERAGE-001"):
        failures.append("a layer without rules was accepted")

    reused = json.loads(json.dumps(registry))
    reused["layers"][0]["rules"][0]["fixtures"] = {
        "accept": {"subject": "ok"},
        "reject": {"subject": "ok"},
    }
    if not validate_registry(root, reused).has_code("DSL-REF-002"):
        failures.append("a rule reusing one fixture for both cases was accepted")

    silent = json.loads(json.dumps(registry))
    silent["layers"][0]["rules"][0]["fixtures"]["reject"] = {"subject": "ok"}
    if not run_rule_fixtures(root, silent).has_code("DSL-FIXTURE-001"):
        failures.append("a reject fixture that does not fire was accepted")

    unknown = json.loads(json.dumps(registry))
    unknown["layers"][0]["rules"][0]["checker"] = "no_such_checker"
    if not validate_registry(root, unknown).has_code("DSL-SCHEMA-001"):
        failures.append("a rule with an unknown checker was accepted")

    extended = json.loads(json.dumps(registry))
    extended["layers"][0]["rules"][0]["terms"] = "extra"
    if not validate_registry(root, extended).has_code("DSL-FIELDS-001"):
        failures.append("a rule with an undeclared field was accepted")

    reordered = json.loads(json.dumps(registry))
    reordered["layers"] = list(reversed(reordered["layers"]))
    if not validate_registry(root, reordered).has_code("DSL-COVERAGE-001"):
        failures.append("a registry declaring layers out of order was accepted")

    partial = json.loads(json.dumps(registry))
    partial["layers"] = [layer for layer in partial["layers"] if layer["id"] != "L4"]
    partial.pop("audit", None)
    if not validate_registry(root, partial).has_code("DSL-COVERAGE-003"):
        failures.append("a missing layer without a stated reason was accepted")

    explained = json.loads(json.dumps(partial))
    explained["audit"] = {
        "missingLayers": {"L4": "this language declares no dependency graph"}
    }
    if validate_registry(root, explained).failed:
        failures.append("a missing layer with a stated reason was rejected")

    duplicated = json.loads(json.dumps(registry))
    duplicated["layers"][1]["rules"][0]["id"] = duplicated["layers"][0]["rules"][0][
        "id"
    ]
    if not validate_registry(root, duplicated).has_code("DSL-TOKEN-002"):
        failures.append("a duplicated rule code was accepted")

    undeclared = json.loads(json.dumps(registry))
    undeclared["audit"] = {"declaredUnregistered": []}
    if not run_code_audit(root, undeclared).has_code("DSL-COVERAGE-002"):
        failures.append("an emitted code outside the declaration was accepted")

    overstated = json.loads(json.dumps(registry))
    overstated["audit"] = {"declaredUnregistered": ["DSL-TEXT-001"]}
    if not run_code_audit(root, overstated).has_code("DSL-COVERAGE-002"):
        failures.append("a debt entry that no longer exists was accepted")

    critical_rule = json.loads(json.dumps(registry))
    critical_rule["layers"][0]["rules"][0]["severity"] = "critical"
    if validate_registry(root, critical_rule).failed:
        failures.append("a rule with severity='critical' was rejected")

    bogus_severity = json.loads(json.dumps(registry))
    bogus_severity["layers"][0]["rules"][0]["severity"] = "bogus"
    if not validate_registry(root, bogus_severity).has_code("DSL-SCHEMA-001"):
        failures.append("a rule with an invalid severity was accepted")

    schema = json.loads(
        (root / "schemas" / "validation-layers.v1.json").read_text(encoding="utf-8")
    )
    id_pattern = re.compile(schema["$defs"]["rule"]["properties"]["id"]["pattern"])
    debt_pattern = re.compile(
        schema["properties"]["audit"]["properties"]["declaredUnregistered"]["items"][
            "pattern"
        ]
    )
    for sample in (
        "DSL-TEXT-001",
        "CODE-SYNTAX-001",
        "CODE-BOUNDARY-001",
        "POLICY-REF-001",
    ):
        if not id_pattern.fullmatch(sample):
            failures.append(f"schema rule.id pattern rejected {sample}")
        if not debt_pattern.fullmatch(sample):
            failures.append(f"schema declaredUnregistered pattern rejected {sample}")
    if id_pattern.fullmatch("code-syntax-001") or debt_pattern.fullmatch(
        "code-syntax-001"
    ):
        failures.append("schema pattern accepted a lowercase code")
    severities = schema["$defs"]["rule"]["properties"]["severity"]["enum"]
    if not {"critical", "error", "warning"} <= set(severities):
        failures.append("schema severity enum must allow critical, error, and warning")


def layer_cli_cases(root: Path, failures: list[str]) -> None:
    """The CLI path is what CI runs, so it must be exercised, not assumed."""
    completed = subprocess.run(
        [
            sys.executable,
            str(root / "src" / "dsl_check.py"),
            "layers",
            "--root",
            str(root),
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        failures.append(
            f"dsl_check layers exited {completed.returncode}: {completed.stdout[-200:]}"
        )
        return
    try:
        payload = json.loads(completed.stdout)
    except ValueError:
        failures.append("dsl_check layers did not emit JSON")
        return
    if payload.get("status") != "passed":
        failures.append(f"dsl_check layers reported {payload.get('status')!r}")
