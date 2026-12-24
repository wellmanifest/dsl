#!/usr/bin/env python3
"""Deterministic conformance checks for execution and recovery profiles."""

from __future__ import annotations

import copy
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
dsl_check = importlib.import_module("dsl_check")
strict_json_loads = importlib.import_module("dsl_primitives").strict_json_loads
validate_manifest = importlib.import_module("dsl_manifest").validate_manifest

SCHEMA_PATH = ROOT / "profiles" / "wellmanifest-profiles.schema.json"
VALID_FIXTURES = ROOT / "examples" / "profiles" / "valid" / "execution-recovery.json"
INVALID_FIXTURES = (
    ROOT / "examples" / "profiles" / "invalid" / "execution-recovery.json"
)

MANIFEST_SCHEMA_PATH = ROOT / "schemas" / "dsl-manifest.schema.json"
MANIFEST_FIXTURES = ROOT / "examples" / "manifests"

# Runs one function of a pinned downstream validator against the current directory.
DOWNSTREAM_RUNNER = """
import importlib.util, json, pathlib, sys
source, function = sys.argv[1:]
spec = importlib.util.spec_from_file_location("downstream", source)
module = importlib.util.module_from_spec(spec)
sys.modules["downstream"] = module
spec.loader.exec_module(module)
root = pathlib.Path.cwd()
if function == "_check_dsl_manifest":
    module.ROOT, module.MANIFEST = root, root / "dsl-manifest.json"
    module._check_dsl_manifest()
else:
    document = json.loads((root / "dsl-manifest.json").read_text(encoding="utf-8"))
    findings = getattr(module, function)(document)
    print(*findings, sep="\\n")
    raise SystemExit(1 if findings else 0)
"""


def load(path: Path) -> Any:
    return strict_json_loads(path.read_text(encoding="utf-8"))


def by_schema(documents: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for document in documents:
        grouped[str(document.get("schema"))].append(document)
    return grouped


def dag_findings(
    slices: list[dict[str, Any]], external_ids: set[str] | None = None
) -> set[str]:
    external_ids = external_ids or set()
    identifiers = [str(item["slice_id"]) for item in slices]
    known = set(identifiers)
    findings: set[str] = set()
    if len(known) != len(identifiers):
        findings.add("PROFILE-DAG-DUPLICATE")
    edges: dict[str, list[str]] = {}
    for item in slices:
        identifier = str(item["slice_id"])
        dependencies = [str(value) for value in item["depends_on"]]
        if identifier in dependencies:
            findings.add("PROFILE-DAG-CYCLE")
        if any(
            value not in known and value not in external_ids for value in dependencies
        ):
            findings.add("PROFILE-DAG-UNKNOWN-DEPENDENCY")
        edges[identifier] = [value for value in dependencies if value in known]

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(identifier: str) -> None:
        if identifier in visiting:
            findings.add("PROFILE-DAG-CYCLE")
            return
        if identifier in visited:
            return
        visiting.add(identifier)
        for dependency in edges.get(identifier, []):
            visit(dependency)
        visiting.remove(identifier)
        visited.add(identifier)

    for identifier in identifiers:
        visit(identifier)
    return findings


def semantic_findings(documents: list[dict[str, Any]]) -> set[str]:
    grouped = by_schema(documents)
    findings: set[str] = set()
    plan_schema = "wellmanifest.dsl/profile/delivery-plan/v1"
    split_request_schema = "wellmanifest.dsl/profile/task-split-request/v1"
    split_result_schema = "wellmanifest.dsl/profile/task-split-result/v1"
    resume_observation_schema = "wellmanifest.dsl/profile/resume-observation/v1"
    resume_decision_schema = "wellmanifest.dsl/profile/resume-decision/v1"
    remote_observation_schema = "wellmanifest.dsl/profile/remote-binding-observation/v1"
    remote_decision_schema = "wellmanifest.dsl/profile/remote-rebind-decision/v1"
    tool_request_schema = "wellmanifest.dsl/profile/tool-action-request/v1"
    tool_result_schema = "wellmanifest.dsl/profile/tool-action-result/v1"

    plans = grouped.get(plan_schema, [])
    for plan in plans:
        findings.update(dag_findings(plan["slices"]))

    requests = {
        str(item["request_id"]): item for item in grouped.get(split_request_schema, [])
    }
    for result in grouped.get(split_result_schema, []):
        request = requests.get(str(result["request_id"]))
        if request is None:
            findings.add("PROFILE-SPLIT-REQUEST-MISSING")
            continue
        if (request["plan_ref"], request["plan_sha256"]) != (
            result["plan_ref"],
            result["plan_sha256"],
        ):
            findings.add("PROFILE-PLAN-MISMATCH")
        if request["oversized_slice_id"] != result["supersedes_slice_id"]:
            findings.add("PROFILE-SPLIT-SLICE-MISMATCH")
        if (
            request["observed_files"] <= request["limit_files"]
            and request["observed_minutes"] <= request["limit_minutes"]
        ):
            findings.add("PROFILE-SPLIT-NOT-OVERSIZED")
        original_ids = {
            str(item["slice_id"]) for plan in plans for item in plan.get("slices", [])
        }
        replacements = result["replacement_slices"]
        findings.update(dag_findings(replacements, original_ids))
        replacement_ids = {str(item["slice_id"]) for item in replacements}
        rebindings = result["dependency_rebindings"]
        superseded = str(result["supersedes_slice_id"])
        if result["state"] == "proposed" and (
            set(rebindings) != {superseded}
            or str(rebindings.get(superseded)) not in replacement_ids
        ):
            findings.add("PROFILE-SPLIT-REBINDING")

    resume_observations = grouped.get(resume_observation_schema, [])
    resume_decisions = grouped.get(resume_decision_schema, [])
    for observation, decision in zip(resume_observations, resume_decisions):
        if (observation["checkpoint_ref"], observation["checkpoint_sha256"]) != (
            decision["checkpoint_ref"],
            decision["checkpoint_sha256"],
        ):
            findings.add("PROFILE-CHECKPOINT-MISMATCH")

    remote_observations = grouped.get(remote_observation_schema, [])
    remote_decisions = grouped.get(remote_decision_schema, [])
    for observation in remote_observations:
        observed_at = datetime.fromisoformat(observation["observed_at"])
        valid_until = datetime.fromisoformat(observation["valid_until"])
        if valid_until <= observed_at:
            findings.add("PROFILE-REMOTE-STALE")
    for observation, decision in zip(remote_observations, remote_decisions):
        binding_fields = ("repository_ref", "remote_name", "route_id", "account_ref")
        if any(observation[field] != decision[field] for field in binding_fields):
            findings.add("PROFILE-REMOTE-BINDING-MISMATCH")

    tool_requests = {
        str(item["action_id"]): item for item in grouped.get(tool_request_schema, [])
    }
    for result in grouped.get(tool_result_schema, []):
        request = tool_requests.get(str(result["action_id"]))
        if request is None:
            findings.add("PROFILE-TOOL-REQUEST-MISSING")
        elif request["capability_ref"] != result["capability_ref"]:
            findings.add("PROFILE-CAPABILITY-MISMATCH")

    for document in documents:
        if document.get("authority_granted") is True:
            findings.add("PROFILE-AUTHORITY-GRANTED")
        if "propose_only" in document and document["propose_only"] is not True:
            findings.add("PROFILE-NOT-PROPOSE-ONLY")
        if document.get("credentials_included") is True:
            findings.add("PROFILE-CREDENTIAL-MATERIAL")
        if document.get("credentials_selected") is True:
            findings.add("PROFILE-CREDENTIAL-SELECTION")
    return findings


def validate_documents(
    validator: Draft202012Validator, documents: list[dict[str, Any]]
) -> set[str]:
    if any(list(validator.iter_errors(document)) for document in documents):
        return {"PROFILE-SCHEMA"}
    return semantic_findings(documents)


def main() -> int:
    schema = load(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    valid_documents = load(VALID_FIXTURES)["documents"]
    valid_findings = validate_documents(validator, valid_documents)
    if valid_findings:
        raise SystemExit(f"valid fixtures rejected: {sorted(valid_findings)}")

    invalid_cases = load(INVALID_FIXTURES)["cases"]
    for case in invalid_cases:
        findings = validate_documents(validator, case["documents"])
        if case["expected"] not in findings:
            raise SystemExit(
                f"invalid fixture {case['name']} missed {case['expected']}: "
                f"{sorted(findings)}"
            )

    print(
        "PROFILE CONTRACT PASS: "
        f"{len(valid_documents)} valid documents, {len(invalid_cases)} invalid cases"
    )
    return 0


def write_domain_profile(root: Path, manifest: dict[str, Any]) -> Path:
    """Lay the fixture out as an adopting repository would."""
    shutil.copyfile(
        MANIFEST_FIXTURES / "domain-profile.source.json", root / "profile.json"
    )
    target = root / "dsl-manifest.json"
    target.write_text(json.dumps(manifest), encoding="utf-8")
    return target


def own_validators_accept(manifest: dict[str, Any]) -> tuple[bool, bool]:
    """Return the verdicts of the reference validator and of the JSON Schema."""
    with tempfile.TemporaryDirectory(prefix="dsl-domain-profile-") as temporary:
        root = Path(temporary)
        report, _ = validate_manifest(write_domain_profile(root, manifest), root)
    schema = Draft202012Validator(load(MANIFEST_SCHEMA_PATH))
    return not report.failed, schema.is_valid(manifest)


def pinned_source(entry: dict[str, str]) -> bytes | None:
    """Read a downstream validator at its pin, or None without a local copy."""
    name = entry["repository"].split("/")[1]
    for parent in ROOT.parents:
        checkout = parent / name
        if (checkout / ".git").exists():
            result = subprocess.run(
                ["git", "show", f"{entry['revision']}:{entry['path']}"],
                cwd=checkout,
                capture_output=True,
                check=False,
            )
            return result.stdout if result.returncode == 0 else None
    return None


def run_downstream(
    entry: dict[str, str], source: bytes, manifest: dict[str, Any]
) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory(prefix="dsl-downstream-") as temporary:
        home = Path(temporary)
        schemas = home / "github" / "wellmanifest" / "dsl" / "schemas"
        schemas.mkdir(parents=True)
        shutil.copy(MANIFEST_SCHEMA_PATH, schemas)
        validator = home / "validator.py"
        validator.write_bytes(source)
        project = home / "project"
        project.mkdir()
        write_domain_profile(project, manifest)
        return subprocess.run(
            [sys.executable, "-B", "-c", DOWNSTREAM_RUNNER, str(validator)]
            + [entry["function"]],
            cwd=project,
            env={**os.environ, "HOME": str(home)},
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )


class DomainProfileManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = load(MANIFEST_FIXTURES / "domain-profile.manifest.json")

    def test_reference_validator_and_schema_accept_the_fixture(self) -> None:
        self.assertEqual(own_validators_accept(self.manifest), (True, True))

    def test_the_declaration_cannot_carry_authority(self) -> None:
        cases: dict[str, tuple[tuple[str, ...], Any]] = {
            "unknown grant": (("grants",), ["deploy"]),
            "effects without an authority schema": (
                ("semantics", "effectModel"),
                "controlled-effects",
            ),
            "model authority": (("llm", "modelAuthority"), "approve"),
        }
        for name, (path, value) in cases.items():
            with self.subTest(name):
                changed = copy.deepcopy(self.manifest)
                target = changed
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                self.assertEqual(own_validators_accept(changed), (False, False))

    def test_pinned_downstream_validators_accept_the_fixture(self) -> None:
        broken = copy.deepcopy(self.manifest)
        broken["artifacts"][0]["digest"] = "sha256:" + "0" * 64
        broken["standardsLock"]["entries"][0]["revision"] = "main"
        for entry in load(MANIFEST_FIXTURES / "downstream-validators.json")[
            "validators"
        ]:
            with self.subTest(entry["repository"]):
                source = pinned_source(entry)
                if source is None:
                    self.skipTest(f"no local copy of {entry['repository']} at its pin")
                digest = "sha256:" + hashlib.sha256(source).hexdigest()
                self.assertEqual(digest, entry["digest"])
                accepted = run_downstream(entry, source, self.manifest)
                self.assertEqual(
                    accepted.returncode, 0, accepted.stdout + accepted.stderr
                )
                self.assertNotIn("pominięto", accepted.stdout)
                refused = run_downstream(entry, source, broken)
                self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)


class DslContractTests(unittest.TestCase):
    def test_profile_contracts(self) -> None:
        self.assertEqual(main(), 0)

    def test_own_manifest_is_current(self) -> None:
        report, _ = validate_manifest(ROOT / "profiles" / "dsl-manifest.json", ROOT)
        self.assertFalse(report.failed, report)

    def test_dsl_check_selftest(self) -> None:
        self.assertEqual(dsl_check.self_test(), 0)

    def test_duplicate_json_keys_rejected(self) -> None:
        with self.assertRaises(ValueError):
            strict_json_loads('{"a": 1, "a": 2}')


if __name__ == "__main__":
    unittest.main()
