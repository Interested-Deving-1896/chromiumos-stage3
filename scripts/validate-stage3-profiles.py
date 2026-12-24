#!/usr/bin/env python3
"""Validate the two Stage3 profile contracts using only the Python standard library."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = ROOT / "stage3" / "profiles"
EXPECTED = {"chromium-browser", "chromiumos"}


def fail(message: str) -> None:
    raise ValueError(message)


def load_profile(name: str) -> dict:
    path = PROFILE_DIR / f"{name}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.relative_to(ROOT)}: {exc}")
    if not isinstance(data, dict):
        fail(f"{path.relative_to(ROOT)}: profile must be an object")
    return data


def validate(name: str, profile: dict) -> None:
    if profile.get("schema_version") != "1.0":
        fail(f"{name}: unsupported schema_version")
    if profile.get("pipeline_id") != name:
        fail(f"{name}: pipeline_id mismatch")
    if profile.get("stage3_root") != f"/stage3/{name}":
        fail(f"{name}: stage3_root must be isolated under /stage3/{name}")
    if profile.get("artifact_namespace") != f"artifacts/{name}/":
        fail(f"{name}: artifact namespace must be isolated")
    if not profile.get("source_authority"):
        fail(f"{name}: source_authority is required")

    storage = profile.get("storage", {})
    if storage.get("backend") != "bdfs-blend":
        fail(f"{name}: storage backend must be bdfs-blend")
    if storage.get("mountpoint") != "/mnt/bdfs-stage3":
        fail(f"{name}: unexpected BDFS mountpoint")
    upper = storage.get("upper", {})
    if upper.get("filesystem") != "btrfs" or upper.get("writable") is not True:
        fail(f"{name}: writable upper must be BTRFS")
    if upper.get("subvolume") != f"stage3/{name}":
        fail(f"{name}: BTRFS upper subvolume is not isolated")
    lower = storage.get("lower", {})
    if (lower.get("filesystem") != "dwarfs" or
            lower.get("immutable") is not True or
            lower.get("digest_required") is not True):
        fail(f"{name}: DwarFS lower must be immutable and digest-pinned")
    expected_scope = f"/mnt/bdfs-stage3/stage3/{name}"
    if storage.get("write_scope") != expected_scope:
        fail(f"{name}: write scope escapes its pipeline namespace")

    execution = profile.get("execution", {})
    if execution.get("status") != "contract-only":
        fail(f"{name}: initial admission state must remain contract-only")
    if execution.get("bdfs_runtime_required") is not True:
        fail(f"{name}: BDFS runtime admission must be explicit")
    if execution.get("build_enabled") is not False:
        fail(f"{name}: builds must remain disabled until runtime qualification")
    if execution.get("host_mutation") is not False:
        fail(f"{name}: host mutation must remain disabled")

    if name == "chromiumos":
        consumes = profile.get("consumes", [])
        if not any(item.startswith("artifacts/chromium-browser/") for item in consumes):
            fail("chromiumos: browser artifact handoff must be explicit")
    elif profile.get("consumes", []):
        fail("chromium-browser: unexpected upstream artifact dependency")


def main() -> int:
    try:
        schema_path = ROOT / "stage3" / "schema" / "stage3-profile.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            fail("Stage3 schema must declare JSON Schema 2020-12")
        profiles = {name: load_profile(name) for name in sorted(EXPECTED)}
        for name, profile in profiles.items():
            validate(name, profile)
        if profiles["chromium-browser"]["stage3_root"] == profiles["chromiumos"]["stage3_root"]:
            fail("browser and OS Stage3 roots must differ")
        if profiles["chromium-browser"]["artifact_namespace"] == profiles["chromiumos"]["artifact_namespace"]:
            fail("browser and OS artifact namespaces must differ")
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"Stage3 profile validation failed: {exc}", file=sys.stderr)
        return 1
    print("Validated Chromium Browser and ChromiumOS Stage3 contracts (contract-only; no build or BDFS mount performed).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
