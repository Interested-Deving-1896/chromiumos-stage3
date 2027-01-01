import json
import unittest
from pathlib import Path


class ChromeM161LineageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "integrations" / "chrome-m161-lineage.json"
        cls.contract = json.loads(path.read_text(encoding="utf-8"))

    def test_announcement_coordinates_are_preserved(self):
        announcement = self.contract["announcement"]
        self.assertEqual(self.contract["milestone"], 161)
        self.assertEqual(announcement["branch_number"], "8219")
        self.assertEqual(announcement["branched_from_main_revision"], 1772400)
        self.assertEqual(announcement["v8_branch"], "16.1")
        self.assertEqual(announcement["skia_branch"], "m161")
        self.assertEqual(announcement["webrtc_branch"], "8219")
        self.assertEqual(announcement["merge_request_milestone"], 161)

    def test_chromium_branch_point_and_tag_are_recorded(self):
        chrome = self.contract["chrome_branch"]
        self.assertEqual(chrome["ref"], "refs/branch-heads/8219")
        self.assertEqual(chrome["branched_from_commit"], "31a9cd53ecb2bf9c61e55562f011d87acd78abf3")
        self.assertEqual(chrome["observed_release_tag"], "161.0.8219.8")
        self.assertEqual(chrome["observed_branch_position"], 30)
        dash = self.contract["chromium_dash_snapshot"]
        self.assertEqual(dash["chromium_main_branch_position"], 1772400)
        self.assertEqual(dash["chromium_main_branch_hash"], chrome["branched_from_commit"])
        self.assertEqual(dash["skia_commit"], "0bcd40cafd14875fc46fa4ed788d48b28dd8e1ea")
        self.assertTrue(dash["schedule_active"])
        self.assertEqual(dash["schedule_phase"], "beta")

    def test_component_refs_do_not_invent_webrtc_mapping(self):
        components = self.contract["components"]
        self.assertEqual(components["v8"]["ref"], "refs/branch-heads/16.1")
        self.assertEqual(components["skia"]["ref"], "refs/heads/chrome/m161")
        self.assertEqual(components["webrtc"]["ref_status"], "announcement_label_only")
        self.assertNotIn("commit", components["webrtc"])

    def test_merge_process_and_no_promotion_policy(self):
        steps = self.contract["merge_process"]
        self.assertEqual(len(steps), 4)
        self.assertIn("24 hours", steps[1])
        self.assertIn("Merge-Request:161", steps[2])
        self.assertIn("approval", steps[3].lower())
        policy = self.contract["promotion_policy"]
        self.assertEqual(policy["default_build_baseline"], "R158")
        self.assertEqual(policy["m161_status"], "release_lineage_recorded_not_build_qualified")
        self.assertFalse(policy["automatic_baseline_change"])
        self.assertFalse(policy["automatic_upstream_merge"])
        self.assertTrue(policy["require_full_image_build_and_board_qualification"])


if __name__ == "__main__":
    unittest.main()
