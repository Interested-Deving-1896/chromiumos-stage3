import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/import-reven-overlay.py"
SPEC = importlib.util.spec_from_file_location("reven_overlay_import", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RevenOverlayImportTests(unittest.TestCase):
    def test_brunch_tag_milestone(self):
        self.assertEqual(
            MODULE.milestone_from_tag("r158-unstable-20261209"), 158
        )
        self.assertIsNone(MODULE.milestone_from_tag("latest"))

    def test_collect_server_versions_without_losing_channel_context(self):
        board = {
            "models": {
                "model-a": {
                    "stable": {"version": "R160-16900.0.0"},
                    "beta": {"version": "R161-16917.0.0"},
                }
            }
        }
        records = MODULE.collect_version_records(board)
        self.assertEqual(len(records), 2)
        self.assertEqual(MODULE.numeric_platform_milestone(records), 161)

    def test_board_key_is_case_insensitive(self):
        payload = {"builds": {"Reven": [{"model-a": {"version": "R161-16917.0.0"}}]}}
        self.assertEqual(
            MODULE.find_board_payload(payload, "reven"),
            [{"model-a": {"version": "R161-16917.0.0"}}],
        )

    def test_current_official_overlay_contract_files(self):
        files = [
            "overlay-reven/README.md", "overlay-reven/toolchain.conf", "overlay-reven/profiles/base/parent",
            "overlay-reven/metadata/layout.conf",
        ]
        self.assertTrue(MODULE.validate_overlay_files(files))
        self.assertFalse(MODULE.validate_overlay_files([name for name in files if not name.endswith("profiles/base/parent")]))

    def test_reconciliation_flags_release_drift(self):
        contract = {"board": "reven"}
        overlay = {"commit": "a" * 40}
        server = {
            "board_found": True,
            "version_records": [{"path": "$", "version": "R161-16917.0.0"}],
            "highest_platform_milestone": 161,
        }
        sebanc = {"milestone": 158}
        report = MODULE.build_report(contract, overlay, server, sebanc)
        self.assertEqual(
            report["reconciliation"]["status"], "review_required"
        )
        self.assertFalse(report["reconciliation"]["automatic_promotion"])

    def test_no_automatic_promotion(self):
        contract = {"board": "reven"}
        overlay = {}
        server = {
            "board_found": True,
            "version_records": [{"path": "$", "version": "R158-1.0.0"}],
            "highest_platform_milestone": 158,
        }
        sebanc = {"milestone": 158}
        report = MODULE.build_report(contract, overlay, server, sebanc)
        self.assertFalse(report["reconciliation"]["automatic_promotion"])
        self.assertFalse(report["policy"]["upstream_code_executed"])


if __name__ == "__main__":
    unittest.main()
