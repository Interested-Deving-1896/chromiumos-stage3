#!/usr/bin/env python3
"""Tests for the Chromium and ChromeOS upstream ecosystem registry."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "upstream-ecosystem.json"
VALIDATOR = ROOT / "scripts" / "validate-upstream-ecosystem.py"


class UpstreamEcosystemTests(unittest.TestCase):
    def test_registry_validator_passes(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)], capture_output=True, text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 GitHub organization catalogs and 5 allowlisted repositories", result.stdout)

    def test_canonical_sources_are_not_replaced_by_github_orgs(self):
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(
            data["authority"]["chromium_browser_source"],
            "https://chromium.googlesource.com/chromium/src",
        )
        self.assertEqual(
            data["authority"]["chromiumos_manifest"],
            "https://chromium.googlesource.com/chromiumos/manifest",
        )
        self.assertEqual(
            data["repositories"][0]["classification"],
            "github-mirror-of-canonical-chromium-source",
        )

    def test_bulk_clone_and_mutating_operations_are_disabled(self):
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(data["policy"]["organization_crawling"], "disabled-unbounded-org-ingestion")
        self.assertEqual(data["policy"]["source_checkout"], "manual-explicit-allowlist-only")
        for key in (
            "automatic_build", "automatic_install", "automatic_device_mutation",
            "automatic_vboot_or_firmware_signing", "automatic_release",
        ):
            self.assertFalse(data["policy"][key])
        chromium = next(
            repo for repo in data["repositories"]
            if repo["full_name"] == "chromium/chromium"
        )
        self.assertEqual(chromium["ingestion"], "metadata-only-no-bulk-clone")

    def test_chromeos_github_org_is_not_platform_manifest(self):
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        chromeos = next(org for org in data["organizations"] if org["id"] == "chromeos")
        self.assertEqual(
            chromeos["classification"],
            "organization-catalog-not-the-canonical-ChromiumOS-manifest",
        )


if __name__ == "__main__":
    unittest.main()
