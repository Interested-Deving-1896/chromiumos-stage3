import json
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
import importlib.util
SPEC = importlib.util.spec_from_file_location("mree_validator", ROOT / "scripts/validate-migration-reverse-engineering-engine.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
validate = MODULE.validate

class MigrationReverseEngineeringEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "integrations/migration-reverse-engineering-engine.json").read_text(encoding="utf-8"))

    def test_contract_validates(self):
        validate(self.data)

    def test_canonical_sources_are_not_github_mirrors(self):
        self.assertTrue(self.data["sources"][0]["canonical_url"].startswith("https://chromium.googlesource.com/"))
        self.assertTrue(self.data["sources"][1]["canonical_url"].startswith("https://chromium.googlesource.com/"))

    def test_three_profiles_are_distinct(self):
        self.assertEqual(set(self.data["profiles"]), {"frontend", "backend", "headless"})
        self.assertIn("Qt 6", self.data["profiles"]["frontend"]["default_stack"])
        self.assertIn("native services", self.data["profiles"]["backend"]["default_stack"])
        self.assertIn("CDP", self.data["profiles"]["headless"]["default_stack"])

    def test_pipeline_is_ordered_and_gated(self):
        self.assertEqual([x["stage"] for x in self.data["pipeline"]], [1, 2, 3, 4, 5, 6])
        self.assertTrue(all(x["gate"] for x in self.data["pipeline"]))

    def test_no_automatic_execution_or_mutation(self):
        policy = self.data["policy"]
        for key in ("source_execution_during_analysis", "automatic_rewrite", "automatic_build", "automatic_install", "automatic_device_mutation", "automatic_firmware_or_vboot_signing"):
            self.assertIs(policy[key], False)

    def test_native_authority_is_explicit(self):
        excluded = " ".join(self.data["explicit_exclusions"])
        self.assertIn("GN-Ninja", excluded)
        self.assertIn("Ash-Chrome", excluded)
        self.assertIn("firmware", excluded)

if __name__ == "__main__":
    unittest.main()
