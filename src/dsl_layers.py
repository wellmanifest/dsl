"""Validation-layer contract: the DSL specification validates its own rules.

A grammar rejects text that cannot be parsed; a schema rejects a shape that does
not fit. Neither answers whether a document *makes sense*. This module makes the
missing vocabulary explicit and, more importantly, **executable**:

* every layer declares the property it proves, in one falsifiable sentence;
* every rule declares one stable code, one actionable remediation, a
  deterministic checker, and two inline fixtures;
* the checker runs those fixtures, so a rule that stops detecting, or a fixture
  that stops failing, breaks the contract instead of vanishing silently.

Fixtures live inside the registry as data. One artefact, no path drift, and the
whole contract can be reviewed in a single diff.

Nothing here reads the network, the clock or the environment. A layer that cannot
be proven deterministically does not belong in the contract.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from dsl_primitives import Report, safe_relative

LAYERS: tuple[str, ...] = ("L0", "L1", "L2", "L3", "L4", "L5", "L6")
REGISTRY_SCHEMA = "wellmanifest.dsl/validation-layers/v1"
REGISTRY_RELATIVE = "spec/validation-layers.json"

#: One family of codes for the whole standard. The layer is an attribute of the
#: rule, never part of its name, so a code cannot drift between layers and still
#: look familiar.
CODE_PATTERN = re.compile(r"^DSL-[A-Z]+(?:-[A-Z]+)?-[0-9]{3}$")
MAX_REGISTRY_BYTES = 262_144
MIN_SENTENCE = 12


class LayerContractError(Exception):
    """A registry problem the caller must fix before rules can run."""


def _registry_path(root: Path) -> Path:
    safe = safe_relative(
        REGISTRY_RELATIVE, "registry path", Report(), Path(REGISTRY_RELATIVE)
    )
    if safe is None:
        raise LayerContractError(f"unsafe registry path: {REGISTRY_RELATIVE}")
    target = root / safe
    if target.is_symlink() or not target.is_file():
        raise LayerContractError(f"registry is missing: {REGISTRY_RELATIVE}")
    if target.stat().st_size > MAX_REGISTRY_BYTES:
        raise LayerContractError(f"registry exceeds {MAX_REGISTRY_BYTES} bytes")
    return target


def _subject(fixture: Any) -> Any:
    return fixture.get("subject") if isinstance(fixture, dict) else None


# --------------------------------------------------------------------------- #
# Rules. Each checker receives (root, fixture) and returns the finding codes
# that fired. An empty list means the document is accepted.
# --------------------------------------------------------------------------- #


def check_text_plain(root: Path, fixture: Any) -> list[str]:
    """L0: the text carries no byte-order mark and no raw control character."""
    subject = _subject(fixture)
    if not isinstance(subject, str):
        return ["DSL-TEXT-001"]
    if "\ufeff" in subject:
        return ["DSL-TEXT-001"]
    if any(ord(char) < 32 and char not in "\n\r\t" for char in subject):
        return ["DSL-TEXT-001"]
    return []


def check_code_shape(root: Path, fixture: Any) -> list[str]:
    """L1: an identifier matches the one closed code pattern of the standard."""
    subject = _subject(fixture)
    return (
        []
        if isinstance(subject, str) and CODE_PATTERN.match(subject)
        else ["DSL-TOKEN-001"]
    )


def check_closed_fields(root: Path, fixture: Any) -> list[str]:
    """L2: a governed fixture declares only its closed field set."""
    if not isinstance(fixture, dict):
        return ["DSL-FIELDS-001"]
    return ["DSL-FIELDS-001"] if set(fixture) - {"schema", "subject"} else []


def check_reference(root: Path, fixture: Any) -> list[str]:
    """L3: every referenced path resolves to a real file inside the repository."""
    subject = _subject(fixture) or {}
    reference = subject.get("reference")
    if not isinstance(reference, str) or not (root / reference).is_file():
        return ["DSL-REF-001"]
    return []


def _graph(fixture: Any) -> tuple[str, dict[str, list[str]]]:
    subject = _subject(fixture) or {}
    start = subject.get("start")
    nodes: dict[str, list[str]] = {}
    for node in subject.get("nodes") or []:
        if isinstance(node, dict) and isinstance(node.get("id"), str):
            deps = node.get("depends_on") or []
            nodes[node["id"]] = [item for item in deps if isinstance(item, str)]
    return (start if isinstance(start, str) else "", nodes)


def check_acyclic(root: Path, fixture: Any) -> list[str]:
    """L4: the declared dependency graph contains no cycle."""
    _, nodes = _graph(fixture)
    visiting: set[str] = set()
    done: set[str] = set()

    def visit(node: str) -> bool:
        if node in visiting:
            return True
        if node in done:
            return False
        visiting.add(node)
        for dependency in nodes.get(node, []):
            if dependency in nodes and visit(dependency):
                return True
        visiting.discard(node)
        done.add(node)
        return False

    return ["DSL-GRAPH-001"] if any(visit(node) for node in nodes) else []


def check_reachable(root: Path, fixture: Any) -> list[str]:
    """L4: every node is reachable from the declared start.

    An edge ``node -> dependency`` means the dependency is consumed by the node,
    so reachability runs along the reverse direction: start, then everything that
    consumes it. Walking the declared direction would label a correctly ordered
    chain as unreachable, which is how this rule was first written and then fixed.
    """
    start, nodes = _graph(fixture)
    if not start or start not in nodes:
        return ["DSL-GRAPH-002"]
    consumers: dict[str, list[str]] = {node: [] for node in nodes}
    for node, dependencies in nodes.items():
        for dependency in dependencies:
            if dependency in consumers:
                consumers[dependency].append(node)
    seen = {start}
    frontier = [start]
    while frontier:
        for consumer in consumers.get(frontier.pop(), []):
            if consumer not in seen:
                seen.add(consumer)
                frontier.append(consumer)
    return ["DSL-GRAPH-002"] if seen != set(nodes) else []


def check_layer_coverage(root: Path, fixture: Any) -> list[str]:
    """L5: each declared layer carries at least one rule."""
    subject = _subject(fixture) or {}
    layers = subject.get("layers")
    if not isinstance(layers, dict):
        return ["DSL-COVERAGE-001"]
    return (
        ["DSL-COVERAGE-001"] if any(not layers.get(layer) for layer in LAYERS) else []
    )


def check_no_authority(root: Path, fixture: Any) -> list[str]:
    """L6: a validated document never claims execution authority."""
    subject = _subject(fixture) or {}
    return ["DSL-AUTH-001"] if subject.get("grantsAuthority") is True else []


CHECKS: dict[str, Callable[[Path, Any], list[str]]] = {
    "text_plain": check_text_plain,
    "code_shape": check_code_shape,
    "closed_fields": check_closed_fields,
    "reference": check_reference,
    "acyclic": check_acyclic,
    "reachable": check_reachable,
    "layer_coverage": check_layer_coverage,
    "no_authority": check_no_authority,
}


# --------------------------------------------------------------------------- #
# Registry validation: shape (L2), identity (L1), references (L3), coverage (L5)
# --------------------------------------------------------------------------- #


def load_registry(root: Path) -> dict[str, Any]:
    try:
        registry = json.loads(_registry_path(root).read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise LayerContractError(f"registry is not valid JSON: {error}") from error
    if not isinstance(registry, dict):
        raise LayerContractError("registry must be a JSON object")
    return registry


def _validate_rule(rule: Any, seen_codes: set[str]) -> Report:
    report = Report()
    path = REGISTRY_RELATIVE
    if not isinstance(rule, dict):
        report.error("DSL-SCHEMA-001", "each rule must be an object", path)
        return report
    expected = {"id", "severity", "proves", "remediation", "checker", "fixtures"}
    if set(rule) != expected:
        report.error("DSL-FIELDS-001", f"rule declares only {sorted(expected)}", path)
        return report

    code = rule.get("id")
    if not isinstance(code, str) or not CODE_PATTERN.match(code):
        report.error(
            "DSL-TOKEN-001", f"rule id {code!r} must match {CODE_PATTERN.pattern}", path
        )
    elif code in seen_codes:
        report.error("DSL-TOKEN-002", f"rule id {code} is declared twice", path)
    else:
        seen_codes.add(code)

    if rule.get("severity") not in {"error", "warning"}:
        report.error(
            "DSL-SCHEMA-001", f"rule {code} severity must be error|warning", path
        )
    for field in ("proves", "remediation"):
        value = rule.get(field)
        if not isinstance(value, str) or len(value) < MIN_SENTENCE:
            report.error(
                "DSL-SCHEMA-001",
                f"rule {code} {field} must be one actionable sentence",
                path,
            )
    if rule.get("checker") not in CHECKS:
        report.error(
            "DSL-SCHEMA-001",
            f"rule {code} has unknown checker {rule.get('checker')!r}",
            path,
        )

    fixtures = rule.get("fixtures")
    if not isinstance(fixtures, dict) or set(fixtures) != {"accept", "reject"}:
        report.error(
            "DSL-SCHEMA-001", f"rule {code} needs accept and reject fixtures", path
        )
        return report
    if not all(isinstance(value, dict) for value in fixtures.values()):
        report.error(
            "DSL-SCHEMA-001", f"rule {code} fixtures must be inline objects", path
        )
    if fixtures.get("accept") == fixtures.get("reject"):
        report.error("DSL-REF-002", f"rule {code} accept and reject must differ", path)
    return report


def validate_registry(root: Path, registry: dict[str, Any]) -> Report:
    """Validate the registry as a governed document, not as a bag of rules."""
    report = Report()
    path = REGISTRY_RELATIVE
    if set(registry) != {"schema", "layers"}:
        report.error(
            "DSL-FIELDS-001", "registry declares only 'schema' and 'layers'", path
        )
        return report
    if registry.get("schema") != REGISTRY_SCHEMA:
        report.error(
            "DSL-SCHEMA-001", f"registry schema must be {REGISTRY_SCHEMA}", path
        )
        return report
    layers = registry.get("layers")
    if not isinstance(layers, list):
        report.error("DSL-SCHEMA-001", "registry.layers must be an array", path)
        return report

    declared = [layer.get("id") for layer in layers if isinstance(layer, dict)]
    if declared != list(LAYERS):
        report.error(
            "DSL-COVERAGE-001",
            f"registry must declare every layer exactly once, in order {LAYERS}",
            path,
        )

    seen_codes: set[str] = set()
    for layer in layers:
        if not isinstance(layer, dict):
            report.error("DSL-SCHEMA-001", "each layer must be an object", path)
            continue
        if set(layer) != {"id", "order", "proves", "rules"}:
            report.error(
                "DSL-FIELDS-001", "layer declares only id/order/proves/rules", path
            )
        proves = layer.get("proves")
        if not isinstance(proves, str) or len(proves) < MIN_SENTENCE:
            report.error(
                "DSL-SCHEMA-001", "layer.proves must state the proven property", path
            )
        rules = layer.get("rules")
        if not isinstance(rules, list) or not rules:
            report.error(
                "DSL-COVERAGE-001", f"layer {layer.get('id')} has no rule", path
            )
            continue
        for rule in rules:
            report.extend(_validate_rule(rule, seen_codes))
    return report


def run_rule_fixtures(root: Path, registry: dict[str, Any]) -> Report:
    """Execute every rule: accept must stay silent, reject must fire its own code."""
    report = Report()
    for layer in registry.get("layers") or []:
        if not isinstance(layer, dict):
            continue
        for rule in layer.get("rules") or []:
            if not isinstance(rule, dict):
                continue
            code = rule.get("id")
            checker = CHECKS.get(rule.get("checker") or "")
            fixtures = rule.get("fixtures")
            if checker is None or not isinstance(fixtures, dict):
                continue
            for kind, expected in (("accept", []), ("reject", [code])):
                try:
                    fired = checker(root, fixtures[kind])
                except (KeyError, TypeError):
                    report.error(
                        "DSL-REF-001",
                        f"rule {code} has no {kind} fixture",
                        REGISTRY_RELATIVE,
                    )
                    continue
                if fired != expected:
                    report.error(
                        "DSL-FIXTURE-001",
                        f"rule {code} {kind} produced {fired}, expected {expected}",
                        REGISTRY_RELATIVE,
                    )
    return report


def check_layers(root: Path) -> Report:
    """Full layer contract: registry shape, identity, references, executed fixtures."""
    report = Report()
    try:
        registry = load_registry(root)
    except LayerContractError as error:
        report.error("DSL-SCHEMA-001", str(error), REGISTRY_RELATIVE)
        return report
    report.extend(validate_registry(root, registry))
    if report.failed:
        return report
    report.extend(run_rule_fixtures(root, registry))
    return report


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

    duplicated = json.loads(json.dumps(registry))
    duplicated["layers"][1]["rules"][0]["id"] = duplicated["layers"][0]["rules"][0][
        "id"
    ]
    if not validate_registry(root, duplicated).has_code("DSL-TOKEN-002"):
        failures.append("a duplicated rule code was accepted")
