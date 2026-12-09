#!/usr/bin/env python3
"""Validate WebAssembly subsystem inventory, authority and fail-closed policy."""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REGISTRY=ROOT/"integrations/webassembly-subsystem.json"
SCHEMA=ROOT/"schemas/webassembly-subsystem.schema.json"
def fail(message):
 print(f"ERROR: {message}",file=sys.stderr); raise SystemExit(1)
try:
 data=json.loads(REGISTRY.read_text(encoding="utf-8"))
 schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
except (OSError,json.JSONDecodeError) as exc: fail(f"cannot read contract inputs: {exc}")
if data.get("schema_version")!=1 or data.get("project")!="chromiumos-stage3" or data.get("id")!="webassembly-subsystem": fail("unexpected contract identity")
if schema.get("$schema")!="https://json-schema.org/draft/2020-12/schema": fail("schema must use JSON Schema 2020-12")
authority=data.get("authority",{})
for key in ("independent_browser_runtime_replacement_allowed","browser_runtime_from_owner_search_allowed","automatic_clone","automatic_build","automatic_install","automatic_runtime","network_access_by_default","host_filesystem_access_by_default","device_mutation","firmware_flash","vboot_signing"):
 if authority.get(key) is not False: fail(f"{key} must remain false")
if authority.get("browser_wasm_runtime")!="Chromium-source-graph-V8-WebAssembly-implementation": fail("Chromium-matched V8 must own browser WebAssembly")
if authority.get("browser_api_and_security")!="Chromium-Blink-and-renderer-process-security-model": fail("Blink/Chromium must own browser API and security integration")
if authority.get("unqualified_state")!="quarantined": fail("unqualified projects must remain quarantined")
records=data.get("repositories",[])
if not records or any(not isinstance(x,list) or len(x)!=4 for x in records): fail("repository records must have four fields")
names=[x[0] for x in records]
if len(names)!=len(set(names)): fail("repository names must be unique")
by_name={x[0]:x for x in records}
for name,status in (("typescript-types-only-wasm-runtime","research-only"),("wasi-fs-access","quarantined"),("wasm-git","quarantined"),("libcurl.js","quarantined"),("qt","excluded-from-wasm-subsystem")):
 if by_name.get(name,[None,None,None])[2]!=status: fail(f"{name} must remain {status}")
if data["optional_runtime_policy"].get("must_not_replace_chromium_browser_runtime") is not True: fail("optional runtimes must not replace Chromium browser runtime")
if data["compiler_and_tooling_policy"].get("must_not_change_chromium_browser_toolchain") is not True: fail("optional compilers must not change Chromium browser toolchain")
for marker in ("chromium_repo_manifest_commit","chromium_DEPS_commit_and_resolved_V8_git_sha","WebAssembly_feature_set_and_proposal_versions","module_SHA256_and_provenance","imports_exports_and_capability_manifest","security_advisory_and_CVE_evidence"):
 if marker not in data.get("source_lock_requirements",[]): fail(f"source lock missing {marker}")
print(f"Validated WebAssembly subsystem: {len(records)} repository classifications, Chromium/V8 authority and fail-closed security gates.")
