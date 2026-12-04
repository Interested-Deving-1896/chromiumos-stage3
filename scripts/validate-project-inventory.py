#!/usr/bin/env python3
"""Validate the pinned ChromiumOS adjacent-project inventory."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "chromiumos-projects.json"
EXPECTED = {
    "cro3", "Cross-compile-kernel-drivers", "CrOSser", "CrOSser-Flex",
    "crosreleasenotifier", "cros-guest-tools", "CrOS-Flex-NestedGPT",
    "crosh", "cros-firmware-builder", "crosec-rs", "crosdl", "sudoCrosh",
    "cros-bazel", "Cr3nroll", "cros-updates", "chromeos-update-directory",
    "scripts", "cros-distribution-system", "chromiumos-platform2-daily-mirror", "RecoMod",
}

def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

try:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read valid JSON from {MANIFEST}: {exc}")

if data.get("schema_version") != 1:
    fail("schema_version must be 1")
projects = data.get("projects")
if not isinstance(projects, list):
    fail("projects must be an array")

names = [p.get("name") for p in projects if isinstance(p, dict)]
if len(names) != len(projects):
    fail("every project entry must be an object with a name")
if len(names) != len(set(names)):
    fail("duplicate project names found")
if set(names) != EXPECTED:
    fail(f"project set mismatch; missing={sorted(EXPECTED-set(names))}, unexpected={sorted(set(names)-EXPECTED)}")

for project in projects:
    name = project["name"]
    revision = project.get("revision", "")
    url = project.get("url", "")
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        fail(f"{name}: revision must be a full 40-character lowercase commit SHA")
    if not url.startswith("https://github.com/Interested-Deving-1896/"):
        fail(f"{name}: URL must point to the expected fork namespace")
    for field in ("role", "integration", "status", "risk", "notes", "upstream"):
        if not isinstance(project.get(field), str) or not project[field].strip():
            fail(f"{name}: missing non-empty {field}")

print(f"Validated {len(projects)} pinned ChromiumOS project entries.")
