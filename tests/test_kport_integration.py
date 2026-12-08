#!/usr/bin/env python3
"""Tests for the KPort integration safety contract."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate-kport-integration.py"
MANIFEST = ROOT / "integrations" / "kport.json"


class KPortIntegrationTests(unittest.TestCase):
    def test_registry_passes(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)], capture_output=True, text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_kport_is_downstream_not_chromiumos_image_builder(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        item = data["integration"]
        self.assertEqual(item["status"], "pinned-reference-metadata-only")
        self.assertIn("building-or-publishing-ChromiumOS-images", item["excluded_scope"])
        self.assertIn("replacing-ChromiumOS-Portage-or-ebuild", item["excluded_scope"])

    def test_bdfs_exchange_is_bidirectional_and_targets_blended_namespace(self):
        item = json.loads(MANIFEST.read_text(encoding="utf-8"))["integration"]
        self.assertEqual(item["namespace_target"], "BDFS Blended Unified Namespace")
        exchange = item["bidirectional_bdfs_exchange"]
        for key in ("stage3_to_bdfs", "bdfs_to_stage3", "bdfs_to_kport", "kport_to_bdfs", "kport_to_stage3", "authority_rule"):
            self.assertTrue(exchange[key])
        self.assertIn("revalidates", exchange["authority_rule"])

    def test_kport_peer_adapter_is_pinned_and_fail_closed(self):
        item = json.loads(MANIFEST.read_text(encoding="utf-8"))["integration"]
        adapter = item["adapter"]
        self.assertEqual(adapter["pull_request"], 101)
        self.assertRegex(adapter["revision"], r"^[0-9a-f]{40}$")
        self.assertIn("quarantined", adapter["directions"]["kport_to_bdfs"])
        self.assertIn("eligible", adapter["directions"]["bdfs_to_kport"])
        self.assertEqual(adapter["status"], "draft-adapter-fixture-CI-passed-review-pending")

    def test_mutating_operations_are_disabled(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for key in ("automatic_build", "automatic_install", "automatic_device_mutation", "automatic_vboot_or_firmware_signing"):
            self.assertFalse(data["policy"][key])


if __name__ == "__main__":
    unittest.main()
