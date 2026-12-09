#!/usr/bin/env python3
"""Tests for Stage3 V8 subsystem policy."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "v8-subsystem.json"
SCHEMA = ROOT / "schemas" / "v8-subsystem.schema.json"
VALIDATOR = ROOT / "scripts" / "validate-v8-subsystem.py"

class V8SubsystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REGISTRY.read_text(encoding="utf-8"))

    def test_validator_passes(self):
        result = subprocess.run([sys.executable, str(VALIDATOR)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("repository classifications", result.stdout)

    def test_browser_v8_is_pinned_by_chromium_deps(self):
        authority = self.data["authority"]
        self.assertEqual(authority["browser_v8_source"], "chromium-src-DEPS-resolved-V8-revision")
        self.assertEqual(authority["build_system"], "chromium-GN-Ninja-depot_tools")
        self.assertFalse(authority["independent_v8_fork_allowed"])

    def test_legacy_and_research_repositories_are_not_promoted(self):
        repos = {item[0]: item for item in self.data["repositories"]}
        self.assertEqual(repos["v8"][2], "quarantined")
        self.assertEqual(repos["v8-cmake"][2], "reference-only")
        self.assertEqual(repos["v8-nocr"][2], "reference-only")
        self.assertEqual(repos["visiblev8"][2], "research-only")
        self.assertEqual(repos["v8-Natives"][2], "research-only")

    def test_optional_adapters_are_separate_from_browser_runtime(self):
        policy = self.data["optional_adapter_policy"]
        self.assertTrue(policy["must_not_replace_chromium_browser_v8"])
        self.assertIn("separate-target-and-process", policy["requirements"])

    def test_mutating_operations_remain_disabled(self):
        for key in ("automatic_clone", "automatic_build", "automatic_install",
                    "automatic_runtime", "device_mutation", "firmware_flash", "vboot_signing"):
            self.assertFalse(self.data["authority"][key])

    def test_schema_is_versioned(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("repositories", schema["required"])

if __name__ == "__main__":
    unittest.main()
