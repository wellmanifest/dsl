"""Check historical wellmanifest/dsl/dsl-02 evidence against the exact source merge."""

import hashlib
import json
import os
import subprocess
import unittest
from pathlib import Path


class HistoricalEvidenceTests(unittest.TestCase):
    def test_domain_profile_source(self):
        repo_root = Path(__file__).resolve().parents[1]

        def unique_keys(pairs):
            obj = dict(pairs)
            if len(obj) != len(pairs):
                raise ValueError("Duplicate JSON key")
            return obj

        raw = (repo_root / "docs/evidence/PR-58.json").read_text(encoding="utf-8")
        doc = json.loads(raw, object_pairs_hook=unique_keys)
        self.assertEqual(
            doc["schema"], "wellmanifest.urg/criterion-evidence-record/v1alpha1"
        )
        self.assertEqual(doc["repository"], "wellmanifest/dsl")
        self.assertEqual(doc["task_ref"], "wellmanifest/dsl/dsl-02")
        self.assertEqual(doc["pr_number"], 58)
        self.assertEqual(
            doc["merge_commit"], "780308f50b42f7a618bc415c09005dd049dc8f5d"
        )
        self.assertEqual(doc["review_id"], "PRR_kwDOTzKVVs8AAAABgxlpRQ")
        self.assertEqual(doc["head_sha"], "186e95563cc41ddc78371e4509f2c09ee58e81dd")
        self.assertEqual(doc["pr_url"], "https://github.com/wellmanifest/dsl/pull/58")
        self.assertEqual(
            set(doc["fixture_files"]),
            {
                "examples/manifests/domain-profile.manifest.json",
                "examples/manifests/domain-profile.source.json",
                "examples/manifests/downstream-validators.json",
            },
        )
        for rel_path, expected_sha in doc["fixture_files"].items():
            # Read the file as merged, even if a later commit changed it.
            ref = doc["merge_commit"] + ":" + rel_path
            source = subprocess.check_output(
                ["git", "--no-replace-objects", "cat-file", "blob", ref],
                cwd=repo_root,
                env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
            )
            self.assertEqual(hashlib.sha256(source).hexdigest(), expected_sha, ref)

        (record,) = doc["evidence_records"]
        self.assertEqual(
            record["criterion_id"], "wellmanifest/dsl/dsl-02#primary:f79ef5ac1b09de14"
        )
        self.assertEqual(
            record["criterion_sha256"],
            "f79ef5ac1b09de142cd6efed925f5174c71edd71bdb69eed4023d5ed1e433330",
        )
        self.assertEqual(
            record["source"],
            doc["pr_url"].removeprefix("https://") + "@" + doc["merge_commit"],
        )
        self.assertEqual(record["criterion_version"], 1)
        self.assertNotEqual(record["actor"], record["verifier_actor"])
        self.assertIs(record["authority"], False)
        self.assertIs(record["acceptance_granted"], False)
        self.assertEqual(record["production_gate"], "HOLD")
