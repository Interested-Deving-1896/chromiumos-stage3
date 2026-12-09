import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "integrations/brave-chromium-core.json"


class BraveCoreContractTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(CONTRACT.read_text())

    def test_validator_passes(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate-brave-chromium-core.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_browser_and_os_profiles_are_separate(self):
        profiles = self.data["profiles"]
        self.assertNotEqual(
            profiles["chromium_browser_core"]["source_authority"],
            profiles["chromiumos_core"]["source_authority"],
        )

    def test_brave_is_not_os_authority_or_default_browser(self):
        profiles = self.data["profiles"]
        self.assertFalse(profiles["chromium_browser_core"]["brave_core_enabled_by_default"])
        self.assertFalse(profiles["chromiumos_core"]["brave_core_is_os_authority"])

    def test_upstream_gap_is_recorded(self):
        repos = self.data["repositories"]
        self.assertNotEqual(repos["upstream"]["package_version"], repos["owned_fork"]["package_version"])
        self.assertNotEqual(repos["upstream"]["chromium_tag"], repos["owned_fork"]["chromium_tag"])
        self.assertFalse(self.data["discovery"]["ancestry_verified"])

    def test_destructive_and_execution_actions_are_disabled(self):
        policy = self.data["policy"]
        for key in ("automatic_fork_reset", "automatic_force_push", "automatic_history_rewrite",
                    "automatic_merge", "execute_package_lifecycle_scripts", "execute_gclient_hooks",
                    "device_mutation", "firmware_flash", "verified_boot_signing"):
            self.assertIs(policy[key], False)


if __name__ == "__main__":
    unittest.main()
