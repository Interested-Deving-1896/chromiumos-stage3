#!/usr/bin/env python3
"""Fetch current public ChromiumOS and Chromium source trees into separate workspaces."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


CHROMIUMOS_MANIFEST = "https://chromium.googlesource.com/chromiumos/manifest"
CHROMIUM_FETCH_URL = "https://chromium.googlesource.com/chromium/src"


def run(command: list[str], cwd: Path | None = None, capture: bool = False) -> str:
    result = subprocess.run(
        command, cwd=cwd, check=False, text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if result.returncode:
        detail = result.stderr.strip() if capture and result.stderr else ""
        raise SystemExit(f"command failed ({result.returncode}): {' '.join(command)}\n{detail}")
    return result.stdout.strip() if capture else ""


def safe_ref(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", value) or value.startswith("-") or ".." in value.split("/"):
        raise argparse.ArgumentTypeError("ref must be a simple branch/tag name")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--chromiumos-ref", type=safe_ref, default="main")
    parser.add_argument("--chromium-ref", type=safe_ref, default="main")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()

    if not 1 <= args.jobs <= 16:
        raise SystemExit("--jobs must be between 1 and 16")
    if os_geteuid() == 0:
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

    # repo manages ChromiumOS as a multi-project manifest checkout.
    run(["repo", "init", "-u", CHROMIUMOS_MANIFEST, "-b", args.chromiumos_ref], cwd=cros_dir)
    run(["repo", "sync", "-c", f"-j{args.jobs}"], cwd=cros_dir)
    pinned_manifest = cros_dir / "manifest-pinned.xml"
    run(["repo", "manifest", "-r", "-o", str(pinned_manifest)], cwd=cros_dir)
    manifest_commit = run(["git", "rev-parse", "HEAD"], cwd=cros_dir / ".repo" / "manifests", capture=True)

    # depot_tools fetch resolves Chromium's DEPS graph; no hooks are executed.
    run(["fetch", "--nohooks", "chromium"], cwd=chromium_dir)
    if args.chromium_ref != "main":
        run(["git", "fetch", "origin", args.chromium_ref], cwd=chromium_dir / "src")
        run(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=chromium_dir / "src")
    chromium_commit = run(["git", "rev-parse", "HEAD"], cwd=chromium_dir / "src", capture=True)
    chromium_deps = run(["gclient", "revinfo"], cwd=chromium_dir, capture=True)

    snapshot = {
        "schema_version": 1,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "chromiumos": {
            "manifest_url": CHROMIUMOS_MANIFEST,
            "requested_ref": args.chromiumos_ref,
            "pinned_manifest_path": str(pinned_manifest),
            "manifest_commit": manifest_commit,
            "resolved_manifest_sha256": hashlib.sha256(pinned_manifest.read_bytes()).hexdigest(),
        },
        "chromium": {
            "source_url": CHROMIUM_FETCH_URL,
            "requested_ref": args.chromium_ref,
            "resolved_commit": chromium_commit,
            "dependency_revisions": chromium_deps,
        },
        "promotion": "not-performed",
    }
    (workspace / "source-acquisition-snapshot.json").write_text(
        json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(snapshot, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
