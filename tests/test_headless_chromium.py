import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "validate_headless_chromium", ROOT / "scripts/validate-headless-chromium.py"
)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class HeadlessChromiumContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "integrations/headless-chromium.json").read_text())

    def test_contract_is_valid(self):
        self.assertEqual(validator.validate(self.data), [])

    def test_lkgr_is_not_a_reproducible_pin(self):
        source = self.data["source_authority"]
        self.assertTrue(source["lkgr_ref_is_moving"])
        self.assertTrue(source["immutable_source_revision_required_for_build"])

    def test_unified_headless_is_default_and_shell_is_legacy(self):
        self.assertEqual(self.data["architecture"]["default_mode"], "unified-chrome-headless")
        self.assertEqual(self.data["architecture"]["legacy_headless_shell"]["status"], "separate-standalone-binary")

    def test_remote_debugging_and_browser_sandbox_are_restricted(self):
        security = self.data["security"]
        self.assertTrue(security["browser_sandbox_required"])
        self.assertFalse(security["disable_sandbox"])
        self.assertEqual(security["remote_debugging_bind"], "loopback-only-by-default")
        self.assertFalse(security["public_remote_debugging_endpoint"])

    def test_optional_providers_do_not_enable_runtime(self):
        self.assertFalse(self.data["security"]["automatic_browser_launch"])
        self.assertFalse(self.data["validation"]["runtime_smoke_test_enabled"])
        self.assertEqual(self.data["integrations"][4]["status"], "optional-provider-adapter-not-required")


if __name__ == "__main__":
    unittest.main()
