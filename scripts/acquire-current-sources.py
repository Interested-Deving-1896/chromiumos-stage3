#!/usr/bin/env python3
"""Fetch and lock canonical ChromiumOS and Chromium source graphs.

The utility performs source acquisition only. It does not run repository hooks,
build scripts, promotion, installation, device operations or release actions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

CHROMIUMOS_MANIFEST = "https://chromium.googlesource.com/chromiumos/manifest"
CHROMIUM_FETCH_URL = "https://chromium.googlesource.com/chromium/src"
FULL_COMMIT = re.compile(r"^[0-9a-fA-F]{40,64}$")
LICENSE_NAMES = {"LICENSE", "LICENSE.txt", "COPYING", "COPYING.txt", "NOTICE", "PATENTS"}


def run(command: list[str], cwd: Path | None = None, capture: bool = False) -> str:
    result = subprocess.run(
        command, cwd=cwd, check=False, text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if result.returncode:
        detail = result.stderr.strip() if capture and result.stderr else ""
        raise SystemExit(
            f"command failed ({result.returncode}): {' '.join(command)}\n{detail}"
        )
    return result.stdout.strip() if capture else ""


def safe_ref(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", value) or value.startswith("-") or ".." in value.split("/"):
        raise argparse.ArgumentTypeError("ref must be a simple branch/tag name")
    return value


def project_lock_from_manifest(manifest_path: Path, checkout: Path) -> list[dict[str, str | list[str] | None]]:
    """Resolve every flattened repo-manifest project to its checked-out commit."""
    root = ET.parse(manifest_path).getroot()
    remotes = {
        node.attrib["name"]: node.attrib.get("fetch", "")
        for node in root.iter("remote") if node.attrib.get("name")
    }
    projects: list[dict[str, str | list[str] | None]] = []
    seen_paths: set[str] = set()
    checkout_root = checkout.resolve()

    for node in root.iter("project"):
        name = node.attrib.get("name")
        path_value = node.attrib.get("path", name)
        remote_name = node.attrib.get("remote", "")
        declared_revision = node.attrib.get("revision", "")
        if not name or not path_value or not remote_name or not declared_revision:
            raise SystemExit(f"incomplete project entry in pinned manifest: {node.attrib}")
        if Path(path_value).is_absolute() or ".." in Path(path_value).parts:
            raise SystemExit(f"unsafe project path in pinned manifest: {path_value}")
        if path_value in seen_paths:
            raise SystemExit(f"duplicate project path in pinned manifest: {path_value}")
        seen_paths.add(path_value)

        project_dir = (checkout / path_value).resolve(strict=True)
        if not project_dir.is_relative_to(checkout_root):
            raise SystemExit(f"project path escapes checkout: {path_value}")
        if project_dir.is_symlink() or not (project_dir / ".git").exists():
            # repo may use a .git file rather than a directory; exists() handles both.
            if not (project_dir / ".git").is_file():
                raise SystemExit(f"project is not a Git checkout: {path_value}")

        actual_revision = run(["git", "rev-parse", "HEAD"], cwd=project_dir, capture=True)
        if not FULL_COMMIT.fullmatch(declared_revision):
            raise SystemExit(f"manifest did not pin {name} to a full commit: {declared_revision}")
        if actual_revision.lower() != declared_revision.lower():
            raise SystemExit(
                f"project revision mismatch for {name}: manifest={declared_revision}, checkout={actual_revision}"
            )
        top_level = run(["git", "ls-tree", "--name-only", "HEAD"], cwd=project_dir, capture=True).splitlines()
        license_files = sorted(item for item in top_level if item.upper() in LICENSE_NAMES)
        projects.append({
            "name": name,
            "path": path_value,
            "remote_name": remote_name,
            "remote": remotes.get(remote_name, ""),
            "revision": actual_revision,
            "license_files": license_files,
        })

    if not projects:
        raise SystemExit("pinned manifest contains no project entries")
    return sorted(projects, key=lambda item: str(item["path"]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--chromiumos-ref", type=safe_ref, default="main")
    parser.add_argument("--chromium-ref", type=safe_ref, default="main")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()

    if not 1 <= args.jobs <= 16:
        raise SystemExit("--jobs must be between 1 and 16")
    if os.geteuid() == 0:
        raise SystemExit("refusing to run source acquisition as root")
    for tool in ("repo", "fetch", "gclient", "git"):
        if shutil.which(tool) is None:
            raise SystemExit(f"required tool not found in PATH: {tool}")

    requested_workspace = args.workspace.expanduser()
    if requested_workspace.is_symlink():
        raise SystemExit("workspace must not be a symlink")
    requested_workspace.mkdir(parents=True, exist_ok=True)
    workspace = requested_workspace.resolve()
    cros_dir = workspace / "chromiumos"
    chromium_dir = workspace / "chromium"
    for path in (cros_dir, chromium_dir):
        if path.is_symlink():
            raise SystemExit(f"refusing symlink source directory: {path}")
        if path.exists() and any(path.iterdir()):
            raise SystemExit(f"refusing to overwrite non-empty source directory: {path}")
        path.mkdir(parents=True, exist_ok=True)

    # repo resolves the complete selected ChromiumOS manifest project graph.
    run(["repo", "init", "-u", CHROMIUMOS_MANIFEST, "-b", args.chromiumos_ref], cwd=cros_dir)
    run(["repo", "sync", "-c", f"-j{args.jobs}"], cwd=cros_dir)
    pinned_manifest = cros_dir / "manifest-pinned.xml"
    run(["repo", "manifest", "-r", "-o", str(pinned_manifest)], cwd=cros_dir)
    manifest_commit = run(
        ["git", "rev-parse", "HEAD"], cwd=cros_dir / ".repo" / "manifests", capture=True
    )
    project_locks = project_lock_from_manifest(pinned_manifest, cros_dir)

    # depot_tools resolves Chromium's DEPS graph; --nohooks prevents hook execution.
    run(["fetch", "--nohooks", "chromium"], cwd=chromium_dir)
    if args.chromium_ref != "main":
        run(["git", "fetch", "origin", args.chromium_ref], cwd=chromium_dir / "src")
        run(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=chromium_dir / "src")
        run(["gclient", "sync", "--nohooks"], cwd=chromium_dir)
    chromium_commit = run(
        ["git", "rev-parse", "HEAD"], cwd=chromium_dir / "src", capture=True
    )
    chromium_deps = run(["gclient", "revinfo"], cwd=chromium_dir, capture=True)

    snapshot = {
        "schema_version": 2,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "chromiumos": {
            "manifest_url": CHROMIUMOS_MANIFEST,
            "requested_ref": args.chromiumos_ref,
            "manifest_commit": manifest_commit,
            "pinned_manifest_sha256": hashlib.sha256(pinned_manifest.read_bytes()).hexdigest(),
            "project_count": len(project_locks),
            "projects": project_locks,
        },
        "chromium": {
            "source_url": CHROMIUM_FETCH_URL,
            "requested_ref": args.chromium_ref,
            "resolved_commit": chromium_commit,
            "dependency_revisions": chromium_deps,
            "dependency_revisions_sha256": hashlib.sha256(chromium_deps.encode("utf-8")).hexdigest(),
        },
        "promotion": "not-performed",
        "source_state": "fetched-and-project-revisions-verified; license-review-and-BDFS-ingestion-pending",
    }
    snapshot_path = workspace / "source-acquisition-snapshot.json"
    snapshot_path.write_text(
        json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({"snapshot_path": str(snapshot_path), **snapshot}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
