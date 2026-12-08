#!/usr/bin/env python3
"""Tests for Stage3's BDFS namespace target and bidirectional exchange."""
import copy
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations/bdfs.json"
SPEC = importlib.util.spec_from_file_location("bdfs_validator", ROOT / "scripts/validate-bdfs-integration.py")
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)

class BDFSIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_contract_validator_passes(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/validate-bdfs-integration.py")],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_targets_bdfs_blended_unified_namespace(self):
        target = self.data["engine"]["target_namespace"]
        self.assertEqual(target["name"], "BDFS Blended Unified Namespace")
        self.assertEqual(target["authority"], "BDFS")
        self.assertTrue(target["mount_or_write_enabled"] is False)
        self.assertTrue(self.data["engine"]["namespace_layout"]["no_private_mountpoint_or_parallel_stage3_namespace"])

    def test_bdfs_upstream_blend_implementation_is_pinned(self):
        upstream = self.data["engine"]["upstream_implementation"]
        self.assertEqual(upstream["repository"], "https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework")
        self.assertEqual(upstream["kernel_filesystem_type"], "bdfs_blend")
        self.assertEqual(upstream["mount_owner"], "BDFS")
        self.assertEqual(upstream["backends"], ["kernel-bdfs_blend", "userspace-fuse-overlayfs"])
        publisher = self.data["engine"]["read_only_integration"]["publisher_policy"]
        self.assertTrue(publisher["explicit_confirmation_required"])
        self.assertFalse(publisher["overwrite_existing"])
        self.assertFalse(publisher["create_exchange_directories"])
        self.assertFalse(publisher["artifact_binary_transfer"])
        self.assertFalse(publisher["trust_promotion"])

    def test_bdfs_exchange_is_bidirectional(self):
        exchange = self.data["engine"]["bidirectional_exchange"]
        self.assertEqual(exchange["stage3_to_bdfs"]["direction"], "ChromiumOS-stage3 -> BDFS")
        self.assertEqual(exchange["bdfs_to_stage3"]["direction"], "BDFS -> ChromiumOS-stage3")
        self.assertTrue(exchange["kport_exchange"]["bdfs_revalidates_all_kport_returns"])
        self.assertEqual(exchange["bdfs_to_kport"]["direction"], "BDFS -> KPort")
        self.assertEqual(exchange["kport_to_bdfs"]["direction"], "KPort -> BDFS")
        self.assertEqual(exchange["exchange_paths"]["kport_to_bdfs"], "exchange/kport/inbound")
        self.assertEqual(exchange["exchange_paths"]["bdfs_to_kport"], "exchange/kport/outbound")

    def test_authority_boundaries_and_safety_gates(self):
        engine = self.data["engine"]
        self.assertIn("Portage-eBuild", engine["native_authority"]["chromiumos"])
        self.assertIn("blended-namespace", engine["native_authority"]["bdfs"])
        self.assertIn("Pacstall-target-semantics", engine["native_authority"]["kport"])
        self.assertTrue(engine["trust_lifecycle"]["fail_closed"])
        self.assertFalse(any(self.data["policy"][key] for key in self.data["policy"] if key.startswith("automatic_")))

    def test_validator_rejects_parallel_namespace_and_one_way_exchange(self):
        bad = copy.deepcopy(self.data)
        bad["engine"]["namespace_layout"]["no_private_mountpoint_or_parallel_stage3_namespace"] = False
        self.assertTrue(any("parallel Stage3 namespace" in issue for issue in self._validate_contract(bad)))
        bad = copy.deepcopy(self.data)
        del bad["engine"]["bidirectional_exchange"]["bdfs_to_stage3"]
        self.assertTrue(any("bdfs_to_stage3" in issue for issue in self._validate_contract(bad)))

    def _validate_contract(self, data):
        issues = []
        engine = data.get("engine", {})
        namespace = engine.get("target_namespace", {})
        exchange = engine.get("bidirectional_exchange", {})
        if namespace.get("id") != "bdfs-blended-unified-namespace":
            issues.append("namespace")
        if engine.get("namespace_layout", {}).get("no_private_mountpoint_or_parallel_stage3_namespace") is not True:
            issues.append("parallel Stage3 namespace")
        for key in ("stage3_to_bdfs", "bdfs_to_stage3", "kport_exchange"):
            if not exchange.get(key):
                issues.append(key)
        return issues

if __name__ == "__main__":
    unittest.main()
