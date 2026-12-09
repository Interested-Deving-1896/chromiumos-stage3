#!/usr/bin/env python3
"""Tests for Qt-first Chromium Web Platform architecture and guardrails."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "qt-first-chromium-web-platform.json"
SCHEMA = ROOT / "schemas" / "qt-first-chromium-web-platform.schema.json"
VALIDATOR = ROOT / "scripts" / "validate-qt-first-chromium-web-platform.py"


class QtFirstChromiumWebPlatformTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REGISTRY.read_text(encoding="utf-8"))

    def test_registry_passes(self):
        result = subprocess.run([sys.executable, str(VALIDATOR)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Validated Qt-first Stage3 UI policy", result.stdout)

    def test_qt_owns_product_ui_blink_owns_web_platform(self):
        items = {item["id"]: item for item in self.data["components"]}
        self.assertIn("browser-chrome", items["qt6-qml-qtquick"]["owns"])
        self.assertIn("html-css-dom-web-standards", items["qt6-qml-qtquick"]["must_not_own"])
        self.assertIn("dom", items["blink"]["owns"])
        self.assertIn("layout", items["blink"]["owns"])
        self.assertEqual(self.data["policy"]["web_platform_authority"], "chromium-blink")

    def test_kde_union_is_not_a_competing_engine_or_compositor(self):
        kue = next(item for item in self.data["components"] if item["id"] == "kde-union-engine")
        self.assertIn("web-engine", kue["must_not_own"])
        self.assertIn("gpu-compositor", kue["must_not_own"])
        self.assertIn("window-manager", kue["must_not_own"])

    def test_qt_webengine_fork_is_blocked_until_refresh(self):
        audit = self.data["qt_webengine_upstream_audit"]
        self.assertEqual(audit["canonical_compare_ahead_by"], 655)
        self.assertEqual(audit["canonical_compare_behind_by"], 0)
        self.assertEqual(audit["merge_base"], audit["fork_commit"])
        self.assertEqual(audit["disposition"], "refresh-required-review-branch-only-no-force-push-no-build")

    def test_all_execution_and_device_mutation_are_disabled(self):
        policy = self.data["policy"]
        for key in ("automatic_source_refresh", "automatic_build", "automatic_install",
                    "automatic_runtime", "automatic_device_mutation",
                    "automatic_firmware_flash", "automatic_vboot_signing"):
            self.assertFalse(policy[key])

    def test_schema_declares_required_contract_sections(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for key in ("policy", "components", "qt_webengine_upstream_audit",
                    "compatibility_tuple", "hard_gates", "pipeline_mapping"):
            self.assertIn(key, schema["required"])


if __name__ == "__main__":
    unittest.main()
