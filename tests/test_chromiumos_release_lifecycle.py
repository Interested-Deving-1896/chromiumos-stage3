import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "chromiumos_release_validator",
    ROOT / "scripts/validate-chromiumos-release-lifecycle.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ChromiumOSReleaseLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(
            (ROOT / "integrations/chromiumos-release-lifecycle.json").read_text()
        )

    def test_architecture_contract_is_valid(self):
        self.assertEqual(MODULE.validate(self.record), [])

    def test_chrome_milestone_cannot_become_os_version(self):
        record = copy.deepcopy(self.record)
        record["release"]["version"] = "M160"
        record["status"] = "qualified"
        self.assertTrue(any("release.branch" in e for e in MODULE.validate(record)))

    def test_qualified_release_requires_board_and_evidence(self):
        record = copy.deepcopy(self.record)
        record["status"] = "qualified"
        record["release"]["version"] = "1"
        record["release"]["branch"] = "release"
        self.assertTrue(any("board_targets" in e for e in MODULE.validate(record)))

    def test_chromium_dash_is_not_os_authority(self):
        record = copy.deepcopy(self.record)
        record["source_authority"]["chromium_dash_role"] = "ChromiumOS release authority"
        self.assertTrue(any("excluded" in e for e in MODULE.validate(record)))

    def test_automatic_promotion_is_rejected(self):
        record = copy.deepcopy(self.record)
        record["promotion_policy"]["automatic_channel_promotion"] = True
        self.assertTrue(any("automatic_channel_promotion" in e for e in MODULE.validate(record)))

    def test_chromium_dev_cannot_override_policy(self):
        record = copy.deepcopy(self.record)
        record["discovery_sources"]["chromium_dev_group"]["automatic_policy_override"] = True
        self.assertTrue(any("policy override" in e for e in MODULE.validate(record)))

    def test_missing_project_lock_requirement_fails(self):
        record = copy.deepcopy(self.record)
        record["source_authority"]["full_project_lock_required"] = False
        self.assertTrue(any("full_project_lock_required" in e for e in MODULE.validate(record)))


if __name__ == "__main__":
    unittest.main()
