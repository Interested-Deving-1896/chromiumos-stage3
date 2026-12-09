#!/usr/bin/env python3
"""Tests for NodeOS/Aurora Stage3 integration policy."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "nodeos-aurora-nodeos.json"
SCHEMA = ROOT / "schemas" / "nodeos-aurora-nodeos.schema.json"
VALIDATOR = ROOT / "scripts" / "validate-nodeos-aurora-nodeos.py"

class NodeOSAuroraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REGISTRY.read_text(encoding="utf-8"))

    def test_validator_passes(self):
        result = subprocess.run([sys.executable, str(VALIDATOR)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 pinned repositories", result.stdout)

    def test_nodeos_and_aurora_are_reference_only(self):
        repos = {item["name"]: item for item in self.data["repositories"]}
        self.assertEqual(repos["NodeOS/NodeOS"]["disposition"], "reference-only")
        self.assertEqual(repos["Interested-Deving-1896/aurora-NodeOS"]["disposition"], "reference-only")

    def test_aurora_fork_is_identical_to_sampled_upstream_tip(self):
        repos = {item["name"]: item for item in self.data["repositories"]}
        aurora = repos["Interested-Deving-1896/aurora-NodeOS"]
        self.assertEqual(aurora["revision"], aurora["upstream_revision"])
        self.assertEqual(aurora["fork_comparison"], "sampled-master-identical-zero-ahead-zero-behind")

    def test_qt_first_ui_and_chromium_rendering_authority(self):
        authority = self.data["authority"]
        self.assertEqual(authority["default_product_ui"], "qt6-qml-kde-plasma6-kde-union")
        boundaries = self.data["integration_boundaries"]
        self.assertEqual(boundaries["qt_qml_kde_union"], "default-stage3-product-ui")
        self.assertEqual(boundaries["chromium_web_content"], "blink-v8-skia-cc-viz")

    def test_no_automatic_execution_or_host_privileges(self):
        for key in ("automatic_clone", "automatic_npm_install", "npm_lifecycle_scripts",
                    "automatic_build", "automatic_boot", "automatic_install", "automatic_runtime",
                    "host_filesystem_access", "host_network_access", "device_mutation",
                    "firmware_flash", "vboot_signing"):
            self.assertFalse(self.data["authority"][key])

    def test_repositories_are_immutably_pinned(self):
        for item in self.data["repositories"]:
            self.assertRegex(item["revision"], r"^[0-9a-f]{40}$")

    def test_schema_is_versioned(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("repositories", schema["required"])

if __name__ == "__main__":
    unittest.main()
