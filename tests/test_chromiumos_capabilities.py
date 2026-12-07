#!/usr/bin/env python3
"""Fixture tests for the read-only ChromiumOS capability probe."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
PROBE = REPO / "scripts" / "chromiumos-capabilities.sh"


class CapabilityProbeTests(unittest.TestCase):
    def isolate_path(self, bin_dir: Path) -> None:
        bin_dir.mkdir(exist_ok=True)
        for command in ("awk", "sed", "tr", "uname"):
            resolved = shutil.which(command)
            if resolved:
                (bin_dir / command).symlink_to(resolved)

    def run_probe(self, root: Path, arch: str = "test-arch") -> dict:
        isolated_bin = root / "empty-bin"
        self.isolate_path(isolated_bin)
        env = os.environ.copy()
        env["PATH"] = str(isolated_bin)
        env["CHROMEOS_STAGE3_ROOT"] = str(root)
        env["CHROMEOS_STAGE3_ARCH"] = arch
        result = subprocess.run(
            ["/bin/bash", str(PROBE)], check=True, capture_output=True,
            text=True, env=env,
        )
        payload = json.loads(result.stdout)
        self.assertTrue(payload["read_only"])
        self.assertEqual(payload["architecture"], arch)
        return payload

    def test_chromiumos_profile_and_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "etc").mkdir()
            (root / "etc/lsb-release").write_text(
                'CHROMEOS_RELEASE_NAME="ChromeOS"\n'
                'CHROMEOS_RELEASE_BOARD="reven-signed-mp-v3keys"\n',
                encoding="utf-8",
            )
            (root / "etc/os-release").write_text(
                'ID=chromiumos\nVERSION_ID="R144-16500.0.0"\n',
                encoding="utf-8",
            )
            (root / "etc/cros_chroot_version").write_text("fixture\n")
            (root / "var/db/pkg").mkdir(parents=True)
            (root / "var/db/repos/gentoo").mkdir(parents=True)
            (root / "mnt/host/source/src/third_party/chromiumos-overlay").mkdir(parents=True)
            fake_bin = root / "fake-bin"
            self.isolate_path(fake_bin)
            for command in ("emerge", "crew"):
                command_path = fake_bin / command
                command_path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
                command_path.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = str(fake_bin)
            env["CHROMEOS_STAGE3_ROOT"] = str(root)
            env["CHROMEOS_STAGE3_ARCH"] = "x86_64-fixture"
            result = subprocess.run(
                ["/bin/bash", str(PROBE)], check=True, capture_output=True,
                text=True, env=env,
            )
            data = json.loads(result.stdout)
            self.assertEqual(data["variant"], "ChromeOS")
            self.assertEqual(data["release_version"], "R144-16500.0.0")
            self.assertEqual(data["board"], "reven-signed-mp-v3keys")
            self.assertEqual(data["architecture"], "x86_64-fixture")
            self.assertTrue(data["cros_sdk"])
            self.assertTrue(data["tools"]["emerge"])
            self.assertTrue(data["tools"]["crew"])
            self.assertFalse(data["tools"]["veritysetup"])
            self.assertTrue(data["paths"]["portage_package_db"])
            self.assertTrue(data["paths"]["gentoo_repository"])
            self.assertTrue(data["paths"]["chromiumos_overlay"])
            self.assertTrue(data["portage_tree_candidate"])

    def test_unknown_profile_is_valid_json_and_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = self.run_probe(Path(tmp))
            self.assertEqual(data["variant"], "unknown")
            self.assertEqual(data["board"], "unknown")
            self.assertFalse(data["cros_sdk"])
            self.assertFalse(data["portage_tree_candidate"])
            self.assertTrue(all(value is False for value in data["tools"].values()))
            self.assertTrue(all(value is False for value in data["paths"].values()))


if __name__ == "__main__":
    unittest.main()
