#!/usr/bin/env python3
"""Validate the pinned ChromiumOS adjacent-project inventory and build gate."""
import ast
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
if "uses:" in workflow:
    fail("legacy build workflow must not check out code or invoke external actions")
for forbidden in ("build.sh", "upload-artifact", "create-release", "gh release", "sudo ", "apt-get ", "docker build"):
    if forbidden in workflow:
        fail(f"legacy build workflow contains a forbidden execution or publication operation: {forbidden}")
if workflow.count("      - name:") != 1 or "      - name: Explain the block" not in workflow:
    fail("legacy build workflow must contain only the explanatory step")
if "        run: |" not in workflow or workflow.count("          echo ") != 2:
    fail("legacy build workflow step must contain only the two explanatory echo commands")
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

# Parse the recovery importer without executing it or creating bytecode.
for tool_path in ("scripts/import-recovery-artifact.py", "scripts/acquire-current-sources.py"):
    candidate = ROOT / tool_path
    try:
        ast.parse(candidate.read_text(encoding="utf-8"), filename=str(candidate))
    except (OSError, SyntaxError) as exc:
        fail(f"{tool_path} has invalid Python syntax: {exc}")

# Validate the source/recovery acquisition policy without performing network access.
ACQUISITION_MANIFEST = ROOT / "integrations" / "source-acquisition.json"
try:
    acquisition = json.loads(ACQUISITION_MANIFEST.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read valid source acquisition JSON from {ACQUISITION_MANIFEST}: {exc}")

if acquisition.get("schema_version") != 1:
    fail("source acquisition schema_version must be 1")
policy = acquisition.get("policy", {})
if policy.get("discovery_mode") != "continuous" or policy.get("promotion_mode") != "explicit":
    fail("source acquisition must continuously discover but require explicit promotion")
if policy.get("mutable_build_inputs") is not False:
    fail("source acquisition must not mutate pinned build inputs")
if policy.get("unverified_artifact_state") != "quarantined":
    fail("unverified recovery artifacts must remain quarantined")
if policy.get("sha256_required") is not True or policy.get("automatic_flash_or_firmware_write") is not False:
    fail("source acquisition must require SHA-256 and prohibit automatic flashing/firmware writes")

sources = acquisition.get("sources")
if not isinstance(sources, list) or {item.get("id") for item in sources if isinstance(item, dict)} != {
    "chromiumos-public-manifest", "chromium-browser-source"
}:
    fail("source acquisition must define ChromiumOS manifest and Chromium browser sources")
expected_urls = {
    "chromiumos-public-manifest": "https://chromium.googlesource.com/chromiumos/manifest",
    "chromium-browser-source": "https://chromium.googlesource.com/chromium/src",
}
for source in sources:
    if not isinstance(source, dict) or source.get("canonical_url") != expected_urls.get(source.get("id")):
        fail("source acquisition contains an unexpected or non-canonical source endpoint")
    if source.get("ref_policy") != "discover-current-record-immutable-commit":
        fail(f"{source.get('id')}: moving refs must resolve to immutable commits")

artifacts = acquisition.get("artifact_classes")
if not isinstance(artifacts, list) or {item.get("id") for item in artifacts if isinstance(item, dict)} != {
    "google-chromiumos-recovery", "oem-chromeos-recovery"
}:
    fail("source acquisition must define Google and OEM recovery artifact classes")
for artifact in artifacts:
    if not isinstance(artifact, dict):
        fail("recovery artifact entries must be objects")
    if artifact.get("initial_state") != "quarantined" or artifact.get("provenance_required") is not True:
        fail(f"{artifact.get('id')}: recovery artifacts must require provenance and begin quarantined")
    if artifact.get("sha256_required") is not True or artifact.get("license_review") != "required":
        fail(f"{artifact.get('id')}: recovery artifacts must require SHA-256 and license review")

print(
    f"Validated {len(projects)} pinned ChromiumOS project entries, the hard-disabled "
    "legacy build gate, build documentation, and non-executing shell syntax."
)
