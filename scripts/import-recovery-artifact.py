#!/usr/bin/env python3
"""Import a recovery image/binary unchanged into a quarantined content-addressed store."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path, help="local recovery image or binary")
    parser.add_argument("--store", type=Path, default=Path("artifacts/recovery/quarantine"))
    parser.add_argument("--publisher", choices=("google", "oem"), required=True)
    parser.add_argument("--publisher-name", required=True, help="Google or exact OEM/publisher attribution")
    parser.add_argument("--board", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--channel", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--source-url", default="operator-supplied")
    parser.add_argument("--license-status", choices=("pending", "permitted", "restricted"), default="pending")
    parser.add_argument("--max-bytes", type=int, default=16 * 1024 * 1024 * 1024, help="maximum accepted file size (default: 16 GiB)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source = args.artifact.expanduser()
    if source.is_symlink():
        raise SystemExit("refusing symlink input")
    try:
        fd = os.open(source, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError as exc:
        raise SystemExit(f"cannot safely open input: {exc}") from exc

    store = args.store.expanduser()
    store.mkdir(parents=True, exist_ok=True)
    if store.is_symlink() or not store.is_dir():
        os.close(fd)
        raise SystemExit("store must be a real directory, not a symlink")

    digest = hashlib.sha256()
    size = 0
    temp_name = None
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise SystemExit("input must be a regular file")
        if info.st_size > args.max_bytes or args.max_bytes <= 0:
            raise SystemExit("input exceeds the configured positive --max-bytes limit")
        with os.fdopen(fd, "rb", closefd=True) as incoming:
            with tempfile.NamedTemporaryFile(mode="wb", dir=store, prefix=".import-", delete=False) as outgoing:
                temp_name = outgoing.name
                while True:
                    block = incoming.read(1024 * 1024)
                    if not block:
                        break
                    size += len(block)
                    if size > args.max_bytes:
                        raise SystemExit("input grew beyond the configured --max-bytes limit")
                    digest.update(block)
                    outgoing.write(block)
                outgoing.flush()
                os.fsync(outgoing.fileno())

        sha256 = digest.hexdigest()
        suffix = source.suffix[:16] if source.suffix and source.suffix not in (".", "..") else ".bin"
        target = store / f"{sha256}{suffix}"
        if target.exists():
            os.unlink(temp_name)
            temp_name = None
        else:
            os.replace(temp_name, target)
            temp_name = None

        metadata = {
            "schema_version": 1,
            "artifact_sha256": sha256,
            "original_filename": source.name,
            "stored_filename": target.name,
            "size_bytes": size,
            "publisher_class": args.publisher,
            "publisher_name": args.publisher_name,
            "source_url": args.source_url,
            "board": args.board,
            "model": args.model,
            "channel": args.channel,
            "version": args.version,
            "license_status": args.license_status,
            "signature_verification": "not_performed",
            "integrity_status": "sha256-recorded",
            "trust_state": "quarantined",
            "imported_at": datetime.now(timezone.utc).isoformat(),
            "original_bytes_preserved": True,
            "extracted": False,
        }
        sidecar = target.with_name(target.name + ".metadata.json")
        if not sidecar.exists():
            fd_meta, temp_meta = tempfile.mkstemp(prefix=".metadata-", dir=store)
            try:
                with os.fdopen(fd_meta, "w", encoding="utf-8") as stream:
                    json.dump(metadata, stream, indent=2, sort_keys=True)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp_meta, sidecar)
            finally:
                if os.path.exists(temp_meta):
                    os.unlink(temp_meta)
        print(json.dumps(metadata, indent=2, sort_keys=True))
        return 0
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


if __name__ == "__main__":
    raise SystemExit(main())
