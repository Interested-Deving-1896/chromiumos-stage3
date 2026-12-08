#!/usr/bin/env python3
"""Fixture tests for the read-only BDFS namespace probe."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("bdfs_namespace_probe", ROOT / "scripts/bdfs-namespace-probe.py")
PROBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROBE)

class BDFSNamespaceProbeTests(unittest.TestCase):
    def make_cli(self, root, payload, exit_code=0):
        binary = root / "bdfs-fixture"
        binary.write_text("#!/usr/bin/env python3\nimport json\nprint(json.dumps(" + repr(payload) + "))\n", encoding="utf-8")
        binary.chmod(0o755)
        return binary

    def make_mountinfo(self, root, fs_type="bdfs_blend"):
        path = root / "mountinfo"
        path.write_text(f"41 25 0:38 / /mnt/bdfs rw,relatime - {fs_type} bdfs rw\n", encoding="utf-8")
        return path

    def test_read_only_status_and_kernel_blend_mount(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = self.make_cli(root, {"daemon": {"status": 0, "data": {"active_mounts": 1}}, "partitions": []})
            mountinfo = self.make_mountinfo(root)
            args = type("Args", (), {"bdfs_bin": str(cli), "mountpoint": "/mnt/bdfs", "mountinfo": str(mountinfo), "timeout": 2})()
            report = PROBE.inspect(args)
            self.assertTrue(report["read_only"])
            self.assertEqual(report["namespace_mount"]["backend"], "kernel-bdfs-blend")

    def test_userspace_fuse_backend_is_recognized(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = self.make_cli(root, {"daemon": {"status": 0, "data": {"active_mounts": 1}}, "partitions": []})
            mountinfo = self.make_mountinfo(root, "fuse.overlayfs")
            args = type("Args", (), {"bdfs_bin": str(cli), "mountpoint": "/mnt/bdfs", "mountinfo": str(mountinfo), "timeout": 2})()
            report = PROBE.inspect(args)
            self.assertEqual(report["namespace_mount"]["backend"], "userspace-fuse-overlayfs-candidate")

    def test_unmounted_path_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = self.make_cli(root, {"daemon": {"status": 0, "data": {"active_mounts": 0}}, "partitions": []})
            mountinfo = self.make_mountinfo(root)
            args = type("Args", (), {"bdfs_bin": str(cli), "mountpoint": "/mnt/not-mounted", "mountinfo": str(mountinfo), "timeout": 2})()
            with self.assertRaisesRegex(ValueError, "not mounted"):
                PROBE.inspect(args)

    def test_unknown_filesystem_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = self.make_cli(root, {"daemon": {"status": 0, "data": {"active_mounts": 1}}, "partitions": []})
            mountinfo = self.make_mountinfo(root, "ext4")
            args = type("Args", (), {"bdfs_bin": str(cli), "mountpoint": "/mnt/bdfs", "mountinfo": str(mountinfo), "timeout": 2})()
            with self.assertRaisesRegex(ValueError, "not a recognized BDFS blend backend"):
                PROBE.inspect(args)

if __name__ == "__main__":
    unittest.main()
