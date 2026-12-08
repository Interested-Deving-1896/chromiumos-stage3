#!/usr/bin/env python3
"""Tests for the declarative KDE source-engine contracts."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate-kde-source-engines.py"
MANIFEST = ROOT / "integrations" / "kde-source-engines.json"


class KDESourceEngineTests(unittest.TestCase):
    def test_registry_passes(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)], capture_output=True, text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Validated 2 KDE source-engine contracts", result.stdout)

    def test_build_install_and_device_mutation_remain_disabled(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for key in ("automatic_build", "automatic_install", "automatic_device_mutation", "automatic_vboot_or_firmware_signing"):
            self.assertFalse(data["policy"][key])

    def test_chromiumos_keeps_native_build_and_system_ui_authority(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        engine = next(item for item in data["engines"] if item["id"] == "chromiumos-git-source-to-kde")
        adapter = engine["kde_adapter"]
        self.assertIn("repo-GN-Ninja-Portage", adapter["native_build_authority"])
        self.assertIn("KDE-Plasma-6-is-the-intended-default-Stage3-downstream-session", adapter["system_ui_policy"])
        self.assertIn("Ash-remains-a-selectable-compatibility-session", adapter["system_ui_policy"])


if __name__ == "__main__":
    unittest.main()
