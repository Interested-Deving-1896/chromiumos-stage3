import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "chromium_dash_intake", ROOT / "scripts/fetch-chromium-dash-branches.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ChromiumDashBranchesTests(unittest.TestCase):
    def test_normalizes_active_branch_records(self):
        branches = MODULE.normalize_payload([
            {"milestone": 160, "chromium_branch": "8195", "schedule_phase": "branch", "schedule_active": True},
            {"milestone": 159, "chromium_branch": 8147, "schedule_phase": "beta"},
        ])
        self.assertEqual(branches[0]["branch_ref"], "refs/branch-heads/8195")
        self.assertEqual(branches[1]["branch_number"], "8147")

    def test_rejects_non_array_or_empty_response(self):
        for value in ({}, [], None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                MODULE.normalize_payload(value)

    def test_rejects_invalid_branch_number(self):
        with self.assertRaisesRegex(ValueError, "chromium_branch"):
            MODULE.normalize_payload([{"milestone": 160, "chromium_branch": "unknown", "schedule_phase": "branch"}])

    def test_rejects_duplicate_milestones(self):
        with self.assertRaisesRegex(ValueError, "duplicate milestone"):
            MODULE.normalize_payload([
                {"milestone": 160, "chromium_branch": "8195", "schedule_phase": "branch"},
                {"milestone": 160, "chromium_branch": "8196", "schedule_phase": "beta"},
            ])

    def test_rejects_duplicate_branch_numbers(self):
        with self.assertRaisesRegex(ValueError, "duplicate Chromium branch"):
            MODULE.normalize_payload([
                {"milestone": 160, "chromium_branch": "8195", "schedule_phase": "branch"},
                {"milestone": 159, "chromium_branch": "8195", "schedule_phase": "beta"},
            ])

    def test_rejects_invalid_schedule_active_type(self):
        with self.assertRaisesRegex(ValueError, "schedule_active"):
            MODULE.normalize_payload([{"milestone": 160, "chromium_branch": "8195", "schedule_phase": "branch", "schedule_active": "true"}])

    def test_snapshot_validation_detects_ref_tampering(self):
        import datetime
        import hashlib
        snapshot = {
            "schema_version": 1,
            "source": {
                "endpoint": MODULE.ENDPOINT,
                "query": "num={n}&only_branched=true&only_active=true",
            },
            "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "raw_payload_sha256": hashlib.sha256(b"fixture").hexdigest(),
            "branches": [{
                "milestone": 160,
                "branch_number": "8195",
                "branch_ref": "refs/branch-heads/9999",
                "schedule_phase": "branch",
            }],
        }
        self.assertTrue(any("branch_ref" in e for e in MODULE.validate_snapshot(snapshot)))


if __name__ == "__main__":
    unittest.main()
