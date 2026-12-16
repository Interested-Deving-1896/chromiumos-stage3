import json
import unittest
from pathlib import Path


class ChromeM160LineageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "integrations" / "chrome-m160-lineage.json"
        cls.contract = json.loads(path.read_text(encoding="utf-8"))

    def test_chromium_branch_point_matches_announcement(self):
        chrome = self.contract["chrome_branch"]
        self.assertEqual(chrome["branch_number"], "8195")
        self.assertEqual(chrome["branched_from_main_revision"], 1758256)
        self.assertEqual(chrome["observed_release_tag"], "160.0.8195.4")
        self.assertEqual(self.contract["chromeos_flex"]["chrome_version"], "160.0.8195.17")

    def test_component_branches_are_recorded_without_guessing_namespaces(self):
        components = self.contract["components"]
        self.assertEqual(components["v8"]["branch"], "16.0")
        self.assertEqual(components["skia"]["announced_branch"], "m160")
        self.assertEqual(components["skia"]["ref"], "refs/heads/chrome/m160")
        self.assertEqual(components["skia"]["ref_status"], "verified")
        self.assertEqual(components["webrtc"]["announced_branch"], "8195")
        self.assertEqual(components["webrtc"]["ref_status"], "commit_pinned_by_chromium_deps")
        self.assertEqual(components["webrtc"]["commit"], "af168e84bf68c2224eb4646cb142d0552276cf8e")

    def test_reven_beta_is_not_promoted_to_default(self):
        cros = self.contract["chromeos_flex"]
        policy = self.contract["promotion_policy"]
        self.assertEqual(cros["board"], "reven")
        self.assertEqual(cros["channel"], "beta")
        self.assertEqual(cros["chrome_version"], "160.0.8195.17")
        self.assertEqual(cros["platform_version"], "16905.10.0")
        self.assertEqual(policy["default_build_baseline"], "R158")
        self.assertEqual(policy["m160_status"], "beta_candidate_only")
        self.assertFalse(policy["automatic_baseline_change"])
        self.assertTrue(policy["require_manifest_and_overlay_verification"])
        self.assertTrue(policy["require_full_build_and_board_qualification"])
        self.assertEqual(cros["board_overlay_ref_status"], "verified")
        self.assertEqual(cros["board_overlay_commit"], "d5193999d9b073fbb85336280160a6aedabf55a0")
        self.assertEqual(len(cros["board_overlay_transport_observations"]), 2)
        self.assertEqual(cros["board_overlay_content_sha256_status"], "verified")
        self.assertEqual(cros["board_overlay_content_sha256"], "7826bd9dbc4d7b0d5af4bf142da4e1b22ccdc03b1242ea37d6854208739bd909")
        self.assertEqual(cros["board_overlay_regular_file_count"], 43)

    def test_merge_process_requires_review(self):
        steps = self.contract["merge_process"]
        self.assertEqual(len(steps), 4)
        self.assertIn("24 hours", steps[1])
        self.assertIn("approval", steps[3].lower())


if __name__ == "__main__":
    unittest.main()
