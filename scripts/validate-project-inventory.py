#!/usr/bin/env python3
"""Validate the pinned ChromiumOS adjacent-project inventory and build gate."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "chromiumos-projects.json"
BUILD_WORKFLOW = ROOT / ".github" / "workflows" / "build.yml"
BUILD_SCRIPT = ROOT / "build.sh"
BUILDING_DOC = ROOT / "BUILDING.md"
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

try:
    workflow = BUILD_WORKFLOW.read_text(encoding="utf-8")
except OSError as exc:
    fail(f"cannot read build workflow {BUILD_WORKFLOW}: {exc}")

if not re.search(r"(?m)^on:\s*$", workflow):
    fail("legacy build workflow must declare an explicit event block")
if not re.search(r"(?m)^  workflow_dispatch:\s*$", workflow):
    fail("legacy build workflow must remain manually discoverable")
if re.search(r"(?m)^  (push|pull_request|schedule):", workflow):
    fail("legacy build workflow must not have automatic triggers")
if not re.search(r"(?m)^    if: \$\{\{\s*false\s*\}\}\s*$", workflow):
    fail("legacy build job must remain hard-disabled")
if "sudo ./build.sh" in workflow:
    fail("legacy build workflow must not invoke the privileged legacy script")
if re.search(r"(?m)^\\s+uses:", workflow):
    fail("legacy build workflow must not check out code or invoke external actions")
for forbidden in ("build.sh", "upload-artifact", "create-release", "gh release", "sudo ", "apt-get ", "docker build"):
    if forbidden in workflow:
        fail(f"legacy build workflow contains a forbidden execution or publication operation: {forbidden}")
if not re.search(r"(?ms)^    steps:\\n      - name: Explain the block\\n        run:\\n          echo ", workflow):
    fail("legacy build workflow must contain only the explanatory, non-building step")
if re.search(r"(?m)^  release:", workflow):
    fail("legacy build workflow must not publish releases")
if not re.search(r"(?m)^permissions:\n  contents: read\s*$", workflow):
    fail("legacy build workflow must retain contents: read permissions only")
for action in re.findall(r"(?m)^\s+uses:\s+([^\s]+)", workflow):
    if not re.fullmatch(r".+@[0-9a-f]{40}", action):
        fail(f"workflow action must be pinned to an immutable commit SHA: {action}")

try:
    building_doc = BUILDING_DOC.read_text(encoding="utf-8")
except OSError as exc:
    fail(f"cannot read build status documentation {BUILDING_DOC}: {exc}")
if "**The legacy build is disabled and must not be run.**" not in building_doc:
    fail("BUILDING.md must prominently state that the legacy build is disabled")
if "There is currently no approved build or release procedure." not in building_doc:
    fail("BUILDING.md must not describe the legacy script as an approved build procedure")

# bash -n parses shell syntax without executing any command in build.sh.
syntax = subprocess.run(
    ["bash", "-n", str(BUILD_SCRIPT)],
    check=False,
    capture_output=True,
    text=True,
)
if syntax.returncode:
    fail(f"legacy build script has invalid shell syntax: {syntax.stderr.strip()}")

print(
    f"Validated {len(projects)} pinned ChromiumOS project entries, the hard-disabled "
    "legacy build gate, build documentation, and non-executing shell syntax."
)
