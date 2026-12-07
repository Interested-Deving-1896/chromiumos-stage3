#!/usr/bin/env python3
"""Tests for the declarative Qt source-engine contract validator."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate-qt-source-engines.py"
MANIFEST = ROOT / "integrations" / "qt-source-engines.json"


class QtSourceEngineTests(unittest.TestCase):
    def test_registry_passes(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)], capture_output=True, text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Validated 2 Qt source-engine contracts", result.stdout)

    def test_registry_keeps_build_and_mutation_disabled(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["policy"]["automatic_build"])
        self.assertFalse(data["policy"]["automatic_install"])
        self.assertFalse(data["policy"]["automatic_device_mutation"])
        self.assertFalse(data["policy"]["automatic_vboot_or_firmware_signing"])
        self.assertTrue(all(e["status"] == "contract-only-no-source-build" for e in data["engines"]))

    def test_historical_wip_is_not_enabled(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        entry = data["historical_references"][0]
        self.assertEqual(entry["disposition"], "historical-research-only")
        self.assertIn("DO NOT LAND", entry["reason"])


if __name__ == "__main__":
    unittest.main()
