#!/usr/bin/env python3
"""Unit tests for complete ChromiumOS manifest project locking."""
from __future__ import annotations

import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

MODULE_PATH = Path(__file__).with_name("acquire-current-sources.py")
SPEC = importlib.util.spec_from_file_location("acquire_current_sources", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class ManifestProjectLockTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.checkout = self.root / "checkout"
        self.project = self.checkout / "project"
        self.project.mkdir(parents=True)
        subprocess.run(["git", "init"], cwd=self.project, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Stage3 Test"], cwd=self.project, check=True)
        subprocess.run(["git", "config", "user.email", "stage3-test@example.invalid"], cwd=self.project, check=True)
        (self.project / "LICENSE").write_text("test license\n", encoding="utf-8")
        subprocess.run(["git", "add", "LICENSE"], cwd=self.project, check=True)
        env = os.environ.copy()
        env.update({
            "GIT_AUTHOR_NAME": "Stage3 Test",
            "GIT_AUTHOR_EMAIL": "stage3-test@example.invalid",
            "GIT_COMMITTER_NAME": "Stage3 Test",
            "GIT_COMMITTER_EMAIL": "stage3-test@example.invalid",
        })
        subprocess.run(["git", "commit", "-m", "fixture"], cwd=self.project, env=env, check=True, capture_output=True)
        self.revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=self.project, check=True,
            capture_output=True, text=True
        ).stdout.strip()

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self, path_value="project", revision=None):
        revision = revision or self.revision
        manifest = self.root / "manifest.xml"
        root = ET.Element("manifest")
        ET.SubElement(root, "remote", {"name": "origin", "fetch": "https://example.invalid/git"})
        ET.SubElement(root, "project", {
            "name": "example/project", "path": path_value,
            "remote": "origin", "revision": revision,
        })
        ET.ElementTree(root).write(manifest, encoding="utf-8", xml_declaration=True)
        return manifest

    def test_records_all_project_identity_and_license_files(self):
        lock = MODULE.project_lock_from_manifest(self.write_manifest(), self.checkout)
        self.assertEqual(len(lock), 1)
        self.assertEqual(lock[0]["name"], "example/project")
        self.assertEqual(lock[0]["revision"], self.revision)
        self.assertEqual(lock[0]["remote"], "https://example.invalid/git")
        self.assertIn("LICENSE", lock[0]["license_files"])

    def test_rejects_path_traversal(self):
        with self.assertRaises(SystemExit):
            MODULE.project_lock_from_manifest(self.write_manifest("../escape"), self.checkout)

    def test_rejects_manifest_checkout_revision_mismatch(self):
        with self.assertRaises(SystemExit):
            MODULE.project_lock_from_manifest(self.write_manifest(revision="0" * 40), self.checkout)


if __name__ == "__main__":
    unittest.main()
