#!/usr/bin/env python3
"""Read-only inspection of an already-mounted BDFS blended namespace."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

BDFS_KERNEL_FS = "bdfs_blend"
BDFS_USERSPACE_FS = {"fuse.overlayfs", "fuse-overlayfs", "fuse"}

def decode_mount_field(value):
    return value.replace("\\040", " ").replace("\\011", "\t").replace("\\012", "\n").replace("\\134", "\\")

def find_mount(mountinfo_path, mountpoint):
    target = os.path.realpath(mountpoint)
    try:
        lines = Path(mountinfo_path).read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ValueError(f"cannot read mount table: {exc}") from exc
    for line in lines:
        left, separator, right = line.partition(" - ")
        if not separator:
            continue
        fields = left.split()
        tail = right.split()
        if len(fields) < 5 or len(tail) < 2:
            continue
        if os.path.realpath(decode_mount_field(fields[4])) == target:
            return {"mountpoint": target, "filesystem_type": tail[0], "source": tail[1]}
    return None

def inspect(args):
    try:
        result = subprocess.run(
            [args.bdfs_bin, "status", "--json"],
            check=False, capture_output=True, text=True, timeout=args.timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"cannot query BDFS read-only status: {exc}") from exc
    if result.returncode != 0:
        raise ValueError(f"bdfs status --json exited {result.returncode}: {result.stderr.strip()}")
    try:
        status = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("BDFS status output is not valid JSON") from exc
    daemon = status.get("daemon")
    if not isinstance(daemon, dict) or daemon.get("status") != 0:
        raise ValueError("BDFS daemon status is unavailable or unhealthy")
    data = daemon.get("data", {})
    report = {
        "read_only": True,
        "bdfs_status_command": [args.bdfs_bin, "status", "--json"],
        "registered_partition_count": len(status.get("partitions", [])),
        "active_blend_mount_count": data.get("active_mounts"),
        "namespace_mount": None,
    }
    if args.mountpoint:
        mount = find_mount(args.mountinfo, args.mountpoint)
        if mount is None:
            raise ValueError("requested BDFS namespace mountpoint is not mounted")
        fs_type = mount["filesystem_type"]
        if fs_type == BDFS_KERNEL_FS:
            backend = "kernel-bdfs-blend"
        elif fs_type in BDFS_USERSPACE_FS:
            backend = "userspace-fuse-overlayfs-candidate"
        else:
            raise ValueError(f"mountpoint filesystem {fs_type!r} is not a recognized BDFS blend backend")
        if not isinstance(data.get("active_mounts"), int) or data["active_mounts"] < 1:
            raise ValueError("BDFS daemon does not report an active blend mount")
        report["namespace_mount"] = {**mount, "backend": backend}
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bdfs-bin", default="bdfs", help="BDFS CLI executable (default: bdfs)")
    parser.add_argument("--mountpoint", help="optional existing BDFS blend mountpoint to verify")
    parser.add_argument("--mountinfo", default="/proc/self/mountinfo", help=argparse.SUPPRESS)
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args), sort_keys=True))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
