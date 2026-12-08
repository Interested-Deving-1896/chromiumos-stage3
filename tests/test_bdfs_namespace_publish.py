#!/usr/bin/env python3
"""Fixture tests for explicit, metadata-only BDFS namespace publishing."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("bdfs_namespace_publish", ROOT / "scripts/bdfs-namespace-publish.py")
PUBLISHER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PUBLISHER)

class BDFSNamespacePublishTests(unittest.TestCase):
    def fixtures(self, root, payload, direction="kport-to-bdfs", trust="quarantined"):
        mount = root / "blend"
        mount.mkdir()
        route = PUBLISHER.ROUTES[direction][0]
        (mount / route).mkdir(parents=True)
        cli = root / "bdfs-fixture"
        cli.write_text('#!/bin/sh\nprintf \'%s\\n\' \'{"daemon":{"status":0,"data":{"active_mounts":1}},"partitions":[]}\'\n', encoding="utf-8")
        cli.chmod(0o755)
        mountinfo = root / "mountinfo"
        mountinfo.write_text(f"41 25 0:38 / {mount} rw,relatime - bdfs_blend bdfs rw\n", encoding="utf-8")
        record = root / "record.json"
        record.write_text(json.dumps({**payload, "trust_state": trust}), encoding="utf-8")
        return type("Args", (), {"confirm_write": True, "direction": direction, "filename": "exchange.json",
                                 "record": str(record), "mountpoint": str(mount), "mountinfo": str(mountinfo),
                                 "bdfs_bin": str(cli), "timeout": 2})()

    def test_kport_metadata_is_written_to_bdfs_inbound(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixtures(Path(tmp), {"record_type": "kport-package-metadata"})
            result = PUBLISHER.publish(args)
            target = Path(result["path"])
            self.assertTrue(result["published"])
            self.assertEqual(target.parent.name, "inbound")
            self.assertEqual(json.loads(target.read_text())["record_type"], "kport-package-metadata")

    def test_bdfs_verified_artifact_is_written_to_kport_outbound(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixtures(Path(tmp), {"record_type": "verified-artifact-descriptor"},
                                 direction="bdfs-to-kport", trust="verified")
            result = PUBLISHER.publish(args)
            self.assertEqual(Path(result["path"]).parent.name, "outbound")

    def test_unverified_artifact_cannot_be_sent_to_kport(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixtures(Path(tmp), {"record_type": "verified-artifact-descriptor"},
                                 direction="bdfs-to-kport", trust="quarantined")
            with self.assertRaisesRegex(ValueError, "trust_state"):
                PUBLISHER.publish(args)

    def test_wrong_record_type_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixtures(Path(tmp), {"record_type": "arbitrary-script"})
            with self.assertRaisesRegex(ValueError, "record_type"):
                PUBLISHER.publish(args)

    def test_existing_record_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixtures(Path(tmp), {"record_type": "kport-package-metadata"})
            target = Path(args.mountpoint) / "exchange/kport/inbound/exchange.json"
            target.write_text("existing", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "cannot publish"):
                PUBLISHER.publish(args)
            self.assertEqual(target.read_text(), "existing")

    def test_explicit_confirmation_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixtures(Path(tmp), {"record_type": "kport-package-metadata"})
            args.confirm_write = False
            with self.assertRaisesRegex(ValueError, "confirm-write"):
                PUBLISHER.publish(args)

if __name__ == "__main__":
    unittest.main()
