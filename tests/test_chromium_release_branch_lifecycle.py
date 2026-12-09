import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "release_validator", ROOT / "scripts/validate-chromium-release-branch-lifecycle.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ChromiumReleaseLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(
            (ROOT / "integrations/chromium-release-branch-lifecycle.json").read_text()
        )

    def test_m160_announcement_record_is_valid(self):
        self.assertEqual(MODULE.validate(self.record), [])

    def test_missing_component_branch_fails_closed(self):
        record = copy.deepcopy(self.record)
        del record["release"]["components"]["v8"]
        self.assertTrue(any("components.v8" in e for e in MODULE.validate(record)))

    def test_shortened_soak_is_rejected(self):
        record = copy.deepcopy(self.record)
        record["merge_policy"]["minimum_canary_or_dev_hours"] = 0
        self.assertTrue(any("24-hour" in e for e in MODULE.validate(record)))

    def test_automatic_merge_is_rejected(self):
        record = copy.deepcopy(self.record)
        record["merge_policy"]["automatic_merge"] = True
        self.assertTrue(any("automatic_merge" in e for e in MODULE.validate(record)))

    def test_milestone_issue_field_must_match(self):
        record = copy.deepcopy(self.record)
        record["merge_policy"]["issue_field_value"] = "159"
        self.assertTrue(any("must match" in e for e in MODULE.validate(record)))

    def test_component_labels_are_not_commit_pins(self):
        self.assertTrue(
            self.record["stage3_policy"]["component_branches_are_alignment_metadata_not_source_pins"]
        )

    def test_live_dash_observation_matches_m160_branch(self):
        observation = self.record["release"]["chromium_dash_observation"]
        self.assertEqual(observation["branch_ref"], "refs/branch-heads/8195")
        self.assertEqual(observation["schedule_phase"], "stable_cut")
        self.assertTrue(observation["schedule_active"])

    def test_dash_branch_mismatch_fails_closed(self):
        record = copy.deepcopy(self.record)
        record["release"]["chromium_dash_observation"]["branch_ref"] = "refs/branch-heads/9999"
        self.assertTrue(any("must match" in e for e in MODULE.validate(record)))


if __name__ == "__main__":
    unittest.main()
