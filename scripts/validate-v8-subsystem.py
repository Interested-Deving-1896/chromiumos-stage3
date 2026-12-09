#!/usr/bin/env python3
"""Validate the Stage3 V8 subsystem contract and Chromium authority boundaries."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "v8-subsystem.json"
SCHEMA = ROOT / "schemas" / "v8-subsystem.schema.json"

def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

try:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read V8 contract inputs: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected schema version or project")
if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
    fail("schema must use JSON Schema 2020-12")
authority = data.get("authority", {})
for key in ("independent_v8_fork_allowed", "automatic_clone", "automatic_build",
            "automatic_install", "automatic_runtime", "device_mutation",
            "firmware_flash", "vboot_signing"):
    if authority.get(key) is not False:
        fail(f"{key} must remain false")
if authority.get("browser_v8_source") != "chromium-src-DEPS-resolved-V8-revision":
    fail("Chromium DEPS must own the browser V8 source revision")
if authority.get("build_system") != "chromium-GN-Ninja-depot_tools":
    fail("Chromium GN/Ninja/depot_tools must remain the browser V8 build authority")
if authority.get("unqualified_state") != "quarantined":
    fail("unqualified repositories must remain quarantined")
repos = data.get("repositories", [])
names = [item[0] for item in repos if isinstance(item, list) and len(item) == 4]
if len(names) != len(repos) or len(names) != len(set(names)):
    fail("repository inventory must contain unique four-field records")
by_name = {item[0]: item for item in repos}
if by_name.get("v8", [None, None, None])[2] != "quarantined":
    fail("owner repository named v8 is not canonical V8 source and must stay quarantined")
if by_name.get("v8-cmake", [None, None, None])[2] != "reference-only":
    fail("alternate CMake port must remain reference-only")
if by_name.get("v8-nocr", [None, None, None])[2] != "reference-only":
    fail("non-Chromium build pipeline must not replace Chromium build authority")
if by_name.get("visiblev8", [None, None, None])[2] != "research-only":
    fail("VisibleV8 instrumentation must remain research-only")
if by_name.get("v8-Natives", [None, None, None])[2] != "research-only":
    fail("V8 internals tooling must remain research-only")
policy = data.get("optional_adapter_policy", {})
if policy.get("must_not_replace_chromium_browser_v8") is not True:
    fail("optional adapters must not replace Chromium browser V8")
for marker in ("chromium_repo_manifest_commit", "chromium_DEPS_commit_and_resolved_V8_git_sha",
               "GN_args_and_toolchain", "license_and_third_party_notices", "security_advisory_evidence"):
    if marker not in data.get("source_lock_requirements", []):
        fail(f"source lock is missing {marker}")
print(f"Validated V8 subsystem: {len(repos)} repository classifications, Chromium DEPS authority, build provenance and safety gates.")
