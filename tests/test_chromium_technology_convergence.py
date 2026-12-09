#!/usr/bin/env python3
"""Tests for the Chromium/Node.js/Electron convergence contract."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "chromium-technology-convergence.json"
SCHEMA = ROOT / "schemas" / "chromium-technology-convergence.schema.json"
VALIDATOR = ROOT / "scripts" / "validate-chromium-technology-convergence.py"

class ChromiumTechnologyConvergenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REGISTRY.read_text(encoding="utf-8"))

    def test_validator_passes(self):
        result = subprocess.run([sys.executable, str(VALIDATOR)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("independent Chromium/Node/Electron authorities", result.stdout)

    def test_node_is_separate_v8_consumer_not_chromium_browser(self):
        authority = self.data["authorities"]
        self.assertEqual(authority["node_runtime"], "canonical-nodejs-node-release-and-build-graph")
        self.assertNotEqual(authority["node_runtime"], authority["chromium_browser"])
        self.assertFalse(self.data["compatibility"]["v8_binary_shared_between_processes"])

    def test_electron_requires_matched_release_tuple(self):
        compatibility = self.data["compatibility"]
        self.assertTrue(compatibility["electron_requires_matched_chromium_node_v8_tuple"])
        self.assertTrue(compatibility["independent_release_cadences"])

    def test_owned_forks_are_not_promoted(self):
        components = {item["id"]: item for item in self.data["components"]}
        self.assertEqual(components["nodejs-owned-fork"]["disposition"], "audit-required")
        self.assertEqual(components["electron-owned-fork"]["disposition"], "audit-required")

    def test_fsa_and_bdfs_fail_closed(self):
        self.assertFalse(self.data["fsa"]["automatic_merge"])
        self.assertFalse(self.data["fsa"]["execute_unreviewed_lifecycle_scripts"])
        self.assertFalse(self.data["bdfs"]["digest_alone_confers_trust"])
        self.assertFalse(self.data["bdfs"]["automatic_trust_promotion"])

    def test_electron_renderer_security_defaults(self):
        security = self.data["security"]
        self.assertTrue(security["electron_renderer_sandbox_required"])
        self.assertTrue(security["electron_context_isolation_required"])
        self.assertFalse(security["electron_node_integration_default"])
        self.assertFalse(security["shared_browser_profile_secrets"])

    def test_production_and_device_operations_disabled(self):
        security = self.data["security"]
        for key in ("device_mutation", "firmware_flash", "verified_boot_signing", "production_release"):
            self.assertFalse(security[key])

    def test_schema_is_versioned(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("components", schema["required"])

if __name__ == "__main__":
    unittest.main()
