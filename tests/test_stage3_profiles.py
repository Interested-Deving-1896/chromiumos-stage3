import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_stage3_profiles", ROOT / "scripts" / "validate-stage3-profiles.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Stage3ProfileTests(unittest.TestCase):
    def test_browser_profile_is_valid(self):
        MODULE.validate("chromium-browser", MODULE.load_profile("chromium-browser"))

    def test_chromiumos_profile_is_valid(self):
        MODULE.validate("chromiumos", MODULE.load_profile("chromiumos"))

    def test_profiles_have_separate_roots_and_artifacts(self):
        browser = MODULE.load_profile("chromium-browser")
        chromiumos = MODULE.load_profile("chromiumos")
        self.assertNotEqual(browser["stage3_root"], chromiumos["stage3_root"])
        self.assertNotEqual(browser["artifact_namespace"], chromiumos["artifact_namespace"])

    def test_browser_artifact_handoff_is_explicit(self):
        chromiumos = MODULE.load_profile("chromiumos")
        self.assertTrue(any(
            item.startswith("artifacts/chromium-browser/")
            for item in chromiumos["consumes"]
        ))

    def test_builds_remain_disabled_before_bdfs_runtime_admission(self):
        for name in MODULE.EXPECTED:
            profile = MODULE.load_profile(name)
            self.assertEqual(profile["execution"]["status"], "contract-only")
            self.assertFalse(profile["execution"]["build_enabled"])
            self.assertFalse(profile["execution"]["host_mutation"])


if __name__ == "__main__":
    unittest.main()
