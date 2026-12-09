import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "integrations/fsa-chromium-source-management.json"


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(CONTRACT.read_text())

    def test_validator_passes(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate-fsa-chromium-source-management.py")],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_live_inventory_is_complete_and_paginated(self):
        inventory = self.data["live_inventory"]
        self.assertEqual(inventory["total_projects"], 380)
        self.assertEqual(inventory["pages"], 4)
        self.assertTrue(inventory["complete"])

    def test_candidates_are_not_treated_as_canonical_or_reclone_targets(self):
        for target in self.data["targets"].values():
            for project in target["candidate_projects"]:
                self.assertIs(project["source_authority_verified"], False)
                self.assertIs(project["reclone_eligible"], False)

    def test_profiles_are_distinct(self):
        self.assertNotEqual(
            self.data["targets"]["chromium_browser"]["canonical_source"],
            self.data["targets"]["chromiumos"]["canonical_source"],
        )

    def test_reclone_disabled_for_both(self):
        for target in self.data["targets"].values():
            self.assertEqual(target["reclone_mode"], "disabled")

    def test_force_push_and_history_rewrite_stay_disabled(self):
        self.assertIs(self.data["policy"]["automatic_force_push"], False)
        self.assertIs(self.data["policy"]["automatic_history_rewrite"], False)
        self.assertIs(self.data["providers"]["shallow_reclone"]["enabled"], False)

    def test_candidate_ids_are_unique_within_profile(self):
        for target in self.data["targets"].values():
            ids = [p["id"] for p in target["candidate_projects"]]
            self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
