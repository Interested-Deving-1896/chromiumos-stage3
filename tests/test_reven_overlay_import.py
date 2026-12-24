import importlib.util
import re
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/import-reven-overlay.py"
SPEC = importlib.util.spec_from_file_location("reven_overlay_import", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RevenOverlayImportTests(unittest.TestCase):
    def test_builder_pin_tracks_verified_flex_stable(self):
        build_script = Path(__file__).resolve().parents[1] / "build.sh"
        match = re.search(
            r"^chromiumos_short_version=(R\d+)$",
            build_script.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "R158")

    def test_stable_release_branch_uses_platform_build_number(self):
        server = {
            "stable_chrome_milestone": 158,
            "version_records": [
                {"channel": "stable", "version": "16868.39.0"}
            ],
        }
        self.assertEqual(
            MODULE.release_branch_for_stable(server),
            "release-R158-16868.B",
        )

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
        self.assertEqual(MODULE.numeric_chrome_milestone(records), 161)

    def test_chrome_milestone_comes_from_chrome_version(self):
        records = MODULE.collect_version_records({
            "models": {
                "model-a": {
                    "servingStable": {
                        "chromeVersion": "160.0.8195.17",
                        "version": "16905.10.0",
                    }
                }
            }
        })
        self.assertEqual(records[0]["version"], "16905.10.0")
        self.assertEqual(records[0]["chrome_milestone"], 160)
        self.assertEqual(records[0]["channel"], "stable")
        self.assertEqual(records[0]["model"], "model-a")
        self.assertEqual(MODULE.numeric_chrome_milestone(records), 160)
        self.assertIsNone(
            MODULE.numeric_chrome_milestone([{"version": "16905.10.0"}])
        )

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

    def test_board_lookup_supports_root_and_wrapped_arrays(self):
        root_payload = [
            {"board": "other", "model": "x", "version": "R159-1.0.0"},
            {"board": "Reven", "model": "model-a", "channel": "stable",
             "version": "R161-16917.0.0"},
        ]
        self.assertEqual(
            MODULE.find_board_payload(root_payload, "reven"),
            [root_payload[1]],
        )
        wrapped_payload = {"builds": root_payload}
        self.assertEqual(
            MODULE.find_board_payload(wrapped_payload, "reven"),
            [root_payload[1]],
        )

    def test_board_lookup_recurses_through_unknown_wrappers(self):
        board = {"stable": {"model-a": {"version": "R161-16917.0.0"}}}
        payload = {"builds": {"ChromeOS": {"serving": {"reven": board}}}}
        self.assertEqual(MODULE.find_board_payload(payload, "reven"), board)

    def test_version_records_preserve_model_and_channel(self):
        records = MODULE.collect_version_records([
            {"board": "reven", "model": "model-a", "channel": "stable",
             "version": "R161-16917.0.0"}
        ])
        self.assertEqual(records[0]["board"], "reven")
        self.assertEqual(records[0]["model"], "model-a")
        self.assertEqual(records[0]["channel"], "stable")

    def test_reconciliation_flags_release_drift(self):
        contract = {"board": "reven"}
        overlay = {"commit": "a" * 40}
        server = {
            "board_found": True,
            "version_records": [{"path": "$", "version": "R161-16917.0.0"}],
            "stable_chrome_milestone": 161,
        }
        sebanc = {"milestone": 158}
        report = MODULE.build_report(contract, overlay, server, sebanc, None)
        self.assertEqual(
            report["reconciliation"]["status"], "review_required"
        )
        self.assertFalse(report["reconciliation"]["automatic_promotion"])

    def test_stable_reconciliation_does_not_use_newer_channels(self):
        contract = {"board": "reven"}
        server = {
            "board_found": True,
            "version_records": [
                {"channel": "stable", "chrome_milestone": 158, "version": "16868.39.0"},
                {"channel": "beta", "chrome_milestone": 160, "version": "16905.10.0"},
                {"channel": "dev", "chrome_milestone": 161, "version": "16916.0.0"},
            ],
            "stable_chrome_milestone": 158,
        }
        report = MODULE.build_report(
            contract, {}, server, {"milestone": 158}, None
        )
        self.assertEqual(report["reconciliation"]["status"], "aligned")
        self.assertIn("Stable M158", report["reconciliation"]["reason"])
        self.assertIn("Beta M160", report["reconciliation"]["reason"])
        self.assertIn("Dev M161", report["reconciliation"]["reason"])

    def test_no_automatic_promotion(self):
        contract = {"board": "reven"}
        overlay = {}
        server = {
            "board_found": True,
            "version_records": [{"path": "$", "version": "R158-1.0.0"}],
            "stable_chrome_milestone": 158,
        }
        sebanc = {"milestone": 158}
        report = MODULE.build_report(contract, overlay, server, sebanc, None)
        self.assertFalse(report["reconciliation"]["automatic_promotion"])
        self.assertFalse(report["policy"]["upstream_code_executed"])


if __name__ == "__main__":
    unittest.main()
