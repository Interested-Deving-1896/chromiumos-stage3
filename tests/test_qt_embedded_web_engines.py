#!/usr/bin/env python3
"""Tests for Qt embedded web technology integration boundaries."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "qt-embedded-web-engines.json"
VALIDATOR = ROOT / "scripts" / "validate-qt-embedded-web-engines.py"

class QtEmbeddedWebEngineTests(unittest.TestCase):
    def test_registry_passes(self):
        result = subprocess.run([sys.executable, str(VALIDATOR)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Validated 3 Qt embedded-web technology records", result.stdout)

    def test_technologies_are_not_conflated(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        items = {item["id"]: item for item in data["technologies"]}
        self.assertIn("matched-release", items["qt-webengine"]["relationship"])
        self.assertIn("separate-Chromium", items["qtcef"]["relationship"])
        self.assertIn("not-Qt-WebEngine", items["qmlweb"]["relationship"])

    def test_only_qt_webengine_is_mapped_to_qt_kde_pipelines(self):
        mapping = json.loads(MANIFEST.read_text(encoding="utf-8"))["pipeline_mapping"]
        for engine in ("chromium-browser-git-source-to-qt", "chromiumos-git-source-to-qt",
                       "chromium-browser-git-source-to-kde", "chromiumos-git-source-to-kde"):
            self.assertEqual(mapping[engine], ["qt-webengine"])
        self.assertFalse(any("qtcef" in value for value in mapping.values()))

    def test_all_execution_is_disabled(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for key in ("automatic_clone", "automatic_build", "automatic_install", "automatic_browser_launch",
                    "automatic_device_mutation", "automatic_firmware_flash", "automatic_vboot_or_firmware_signing"):
            self.assertFalse(data["policy"][key])
        for item in data["technologies"]:
            for key in ("automatic_build", "automatic_install", "automatic_runtime"):
                self.assertFalse(item[key])

if __name__ == "__main__":
    unittest.main()
