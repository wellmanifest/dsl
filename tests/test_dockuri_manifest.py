# SPDX-License-Identifier: Apache-2.0
"""Conformance and live read-only invocation tests for profiles/dockuri.json."""

from __future__ import annotations

import importlib
import inspect
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
MANIFEST_PATH = ROOT / "profiles" / "dockuri.json"
SECRET_PATTERN = re.compile(
    r"(?:"
    + "gh"
    + r"p_|"
    + "github_"
    + r"pat_|"
    + "sk"
    + r"-[A-Za-z0-9_-]{12,}|"
    + "AK"
    + r"IA[0-9A-Z]{16}|"
    + "PRIV"
    + r"ATE KEY|"
    + r"bearer\s+[A-Za-z0-9._-]{16,})",
    re.IGNORECASE,
)


def _load_strict(path: Path) -> dict:
    def unique_object(pairs: list[tuple[str, object]]) -> dict:
        result: dict = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


class DslDockuriManifestTests(unittest.TestCase):
    def _assert_closed_schema(self, schema: object, path: str) -> None:
        self.assertIsInstance(schema, dict, f"{path}: schema must be an object")
        assert isinstance(schema, dict)
        if "anyOf" in schema:
            branches = schema["anyOf"]
            self.assertIsInstance(branches, list, f"{path}.anyOf must be a list")
            self.assertTrue(branches, f"{path}.anyOf must be non-empty")
            for idx, branch in enumerate(branches):
                self._assert_closed_schema(branch, f"{path}.anyOf[{idx}]")
            return
        if "oneOf" in schema:
            branches = schema["oneOf"]
            self.assertIsInstance(branches, list, f"{path}.oneOf must be a list")
            self.assertTrue(branches, f"{path}.oneOf must be non-empty")
            for idx, branch in enumerate(branches):
                self._assert_closed_schema(branch, f"{path}.oneOf[{idx}]")
            return

        stype = schema.get("type")
        if stype == "object":
            additional = schema.get("additionalProperties")
            self.assertIsNot(additional, True, f"{path}: additionalProperties=true is open")
            props = schema.get("properties")
            if isinstance(props, dict) and props:
                for key, sub in props.items():
                    self._assert_closed_schema(sub, f"{path}.properties.{key}")
            else:
                self.assertTrue(
                    additional is False or (isinstance(additional, dict) and bool(additional)),
                    f"{path}: object schema must declare closed properties or typed additionalProperties",
                )
            if isinstance(additional, dict):
                self.assertTrue(additional, f"{path}: empty additionalProperties object is open")
        elif stype == "array":
            items = schema.get("items")
            self.assertIsInstance(items, dict, f"{path}: array schema requires items object")
            self._assert_closed_schema(items, f"{path}.items")
        else:
            self.assertIsNotNone(stype, f"{path}: schema must declare type or anyOf/oneOf")

    def test_manifest_is_closed_read_only_and_secret_free(self) -> None:
        raw_text = MANIFEST_PATH.read_text(encoding="utf-8")
        self.assertIsNone(SECRET_PATTERN.search(raw_text))

        manifest = _load_strict(MANIFEST_PATH)
        self.assertEqual(manifest["schema"], "wellmanifest.dockuri/manifest/v1")
        self.assertEqual(manifest["app"], "wellmanifest-dsl")
        self.assertEqual(manifest["repository"], "https://github.com/wellmanifest/dsl")
        self.assertEqual(manifest["authority"], "catalog_only_no_execution_grant")
        self.assertIs(manifest["grants_execution_authority"], False)

        ops = manifest["operations"]
        self.assertEqual(len(ops), 7)
        ids = [op["id"] for op in ops]
        uris = [op["uri"] for op in ops]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(uris), len(set(uris)))

        for op in ops:
            self.assertTrue(op["uri"].startswith("proc://wellmanifest-dsl/"))
            self.assertTrue(op["uri"].endswith("/v1"))
            self.assertTrue(op["effects"])
            self.assertTrue(set(op["effects"]).issubset({"pure", "read"}))
            self.assertEqual(op["inputSchema"]["type"], "object")
            self.assertIs(op["inputSchema"]["additionalProperties"], False)
            self._assert_closed_schema(op["outputSchema"], f"{op['id']}.outputSchema")

    def test_all_seven_runtime_refs_resolve_match_signatures_and_invoke(self) -> None:
        if str(SRC_DIR) not in sys.path:
            sys.path.insert(0, str(SRC_DIR))
        manifest = _load_strict(MANIFEST_PATH)
        ops_by_id = {op["id"]: op for op in manifest["operations"]}
        resolved: dict[str, object] = {}
        for op in manifest["operations"]:
            rel_path, symbol = op["runtimeRef"].split(":", 1)
            self.assertTrue(rel_path.startswith("src/"), rel_path)
            mod_name = (
                rel_path.removeprefix("src/").removesuffix(".py").replace("/", ".")
            )
            module = importlib.import_module(mod_name)
            target = getattr(module, symbol, None)
            self.assertTrue(callable(target), f"{op['runtimeRef']} is not callable")
            params = set(inspect.signature(target).parameters)
            declared = set(op["inputSchema"]["properties"])
            required = set(op["inputSchema"]["required"])
            self.assertTrue(required.issubset(params))
            self.assertTrue(declared.issubset(params))
            resolved[op["id"]] = target

        # 7/7 live read-only/synthetic invocations and closed outputSchema shape parity
        manifests = resolved["discover_manifests"](ROOT)
        self.assertTrue(manifests)
        self.assertTrue(all(isinstance(item, Path) for item in manifests))

        reg = resolved["load_registry"](ROOT)
        reg_schema = ops_by_id["load_registry"]["outputSchema"]
        self.assertEqual(reg["schema"], reg_schema["properties"]["schema"]["const"])
        self.assertTrue(set(reg_schema["required"]).issubset(reg))
        self.assertTrue(set(reg).issubset(reg_schema["properties"]))
        layer_req = set(reg_schema["properties"]["layers"]["items"]["required"])
        layer_props = set(reg_schema["properties"]["layers"]["items"]["properties"])
        rule_req = set(
            reg_schema["properties"]["layers"]["items"]["properties"]["rules"]["items"]["required"]
        )
        rule_props = set(
            reg_schema["properties"]["layers"]["items"]["properties"]["rules"]["items"]["properties"]
        )
        for layer in reg["layers"]:
            self.assertTrue(layer_req.issubset(layer))
            self.assertTrue(set(layer).issubset(layer_props))
            for rule in layer["rules"]:
                self.assertTrue(rule_req.issubset(rule))
                self.assertTrue(set(rule).issubset(rule_props))
                self.assertEqual(set(rule["fixtures"]), {"accept", "reject"})

        report_props = set(ops_by_id["validate_registry"]["outputSchema"]["properties"])
        reg_report = resolved["validate_registry"](ROOT, reg)
        self.assertEqual(reg_report.findings, [])
        self.assertFalse(reg_report.failed)
        self.assertEqual(report_props, {"findings", "failed"})

        layer_report = resolved["check_layers"](ROOT)
        self.assertEqual(layer_report.findings, [])
        self.assertFalse(layer_report.failed)

        # Verify Finding shape against closed Finding schema on a failing registry check
        bad_report = resolved["validate_registry"](ROOT, {})
        self.assertTrue(bad_report.failed)
        self.assertTrue(bad_report.findings)
        finding_schema = ops_by_id["validate_registry"]["outputSchema"]["properties"]["findings"]["items"]
        severities = set(finding_schema["properties"]["severity"]["enum"])
        for finding in bad_report.findings:
            self.assertIsInstance(finding.code, str)
            self.assertIsInstance(finding.message, str)
            self.assertIsInstance(finding.path, str)
            self.assertIn(finding.severity, severities)

        self.assertIs(resolved["is_dsl_sensitive"](ROOT, "README.md", []), False)
        self.assertEqual(resolved["required_publication_tier"]({}), "basic")

        vm_report, vm_obj = resolved["validate_manifest"](manifests[0], ROOT)
        self.assertEqual(vm_report.findings, [])
        self.assertFalse(vm_report.failed)
        self.assertIsNotNone(vm_obj)
        vm_schema = ops_by_id["validate_manifest"]["outputSchema"]["items"]["anyOf"][1]
        for field in vm_schema["required"]:
            self.assertTrue(hasattr(vm_obj, field), f"missing ValidatedManifest.{field}")


if __name__ == "__main__":
    unittest.main()
