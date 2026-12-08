#!/usr/bin/env python3
"""Publish one typed JSON exchange record into an existing BDFS blend mount."""
import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("bdfs_namespace_probe", ROOT / "scripts/bdfs-namespace-probe.py")
PROBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROBE)

ROUTES = {
    "stage3-to-bdfs": ("exchange/stage3/inbound", {"source-snapshot", "artifact-candidate", "rootfs-metadata-candidate"}, {"quarantined"}),
    "bdfs-to-stage3": ("exchange/stage3/outbound", {"qualification-result", "verified-artifact-descriptor", "provenance-reference"}, {"quarantined", "verified", "eligible"}),
    "bdfs-to-kport": ("exchange/kport/outbound", {"verified-artifact-descriptor"}, {"verified", "eligible"}),
    "kport-to-bdfs": ("exchange/kport/inbound", {"kport-package-metadata", "kport-package-catalog"}, {"quarantined"})
}
FILENAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,123}\.json$")

def publish(args):
    if not args.confirm_write:
        raise ValueError("publishing requires explicit --confirm-write")
    if args.direction not in ROUTES:
        raise ValueError("unsupported exchange direction")
    route, allowed_types, allowed_trust = ROUTES[args.direction]
    if not FILENAME.fullmatch(args.filename):
        raise ValueError("filename must be a simple JSON filename")
    try:
        payload = json.loads(Path(args.record).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read exchange record: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("exchange record must be a JSON object")
    if payload.get("record_type") not in allowed_types:
        raise ValueError(f"record_type is not allowed for {args.direction}")
    if payload.get("trust_state") not in allowed_trust:
        raise ValueError(f"trust_state is not allowed for {args.direction}")
    PROBE.inspect(args)
    root = Path(args.mountpoint)
    if root.is_symlink():
        raise ValueError("BDFS mountpoint must not be a symlink")
    root = root.resolve(strict=True)
    target_dir = root / route
    current = root
    for component in Path(route).parts:
        current = current / component
        if current.is_symlink():
            raise ValueError("BDFS exchange path must not contain symlinks")
    if not target_dir.is_dir():
        raise ValueError(f"BDFS exchange directory must already exist: {target_dir}")
    target = target_dir / args.filename
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    data = (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = None
    created = False
    try:
        fd = os.open(target, flags, 0o600)
        created = True
        with os.fdopen(fd, "wb") as stream:
            fd = None
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError as exc:
        if fd is not None:
            os.close(fd)
        if created:
            try:
                target.unlink()
            except OSError:
                pass
        raise ValueError(f"cannot publish exchange record: {exc}") from exc
    return {"published": True, "direction": args.direction, "path": str(target), "bytes": len(data), "trust_state": payload["trust_state"]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mountpoint", required=True)
    parser.add_argument("--mountinfo", default="/proc/self/mountinfo", help=argparse.SUPPRESS)
    parser.add_argument("--bdfs-bin", default="bdfs")
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--direction", required=True, choices=sorted(ROUTES))
    parser.add_argument("--record", required=True, help="JSON record to publish")
    parser.add_argument("--filename", required=True)
    parser.add_argument("--confirm-write", action="store_true", help="required explicit consent to write one metadata JSON record")
    args = parser.parse_args()
    try:
        print(json.dumps(publish(args), sort_keys=True))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
