#!/usr/bin/env python3
"""Fail-closed validation for the Chromium/Node.js/Electron convergence contract."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "chromium-technology-convergence.json"
SCHEMA = ROOT / "schemas" / "chromium-technology-convergence.schema.json"

def require(condition, message):
    if not condition:
        raise SystemExit(f"ERROR: {message}")

data = json.loads(REGISTRY.read_text(encoding="utf-8"))
schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
require(data.get("contract_version") == "1.0.0", "unsupported contract version")
require(data.get("initiative") == "chromium-technology-convergence", "wrong initiative identifier")
require(data.get("status") != "qualified", "discovery metadata cannot self-promote to qualified")
authority = data.get("authorities", {})
require(authority.get("chromium_browser") == "chromium-src-manifest-DEPS-GN-Ninja", "Chromium browser authority must remain canonical")
require(authority.get("node_runtime") == "canonical-nodejs-node-release-and-build-graph", "Node runtime must retain its own upstream build authority")
require(authority.get("electron_runtime") == "electron-release-matched-chromium-and-node", "Electron must use its matched Chromium/Node release")
require(authority.get("stage3_product_ui") == "qt6-qml-kde-plasma6-kde-union", "Qt/QML/KDE must remain Stage3 product UI authority")
compat = data.get("compatibility", {})
require(compat.get("v8_binary_shared_between_processes") is False, "V8 binaries must not be assumed ABI-shareable")
require(compat.get("electron_requires_matched_chromium_node_v8_tuple") is True, "Electron compatibility tuple is mandatory")
require(compat.get("independent_release_cadences") is True, "project release cadences must remain independent")
components = data.get("components", [])
ids = [item.get("id") for item in components]
require(len(ids) == len(set(ids)) and ids, "component IDs must be unique and non-empty")
by_id = {item["id"]: item for item in components}
for key in ("chromium", "nodejs-upstream", "electron-upstream", "nodejs-owned-fork", "electron-owned-fork"):
    require(key in by_id, f"missing required component: {key}")
require(by_id["chromium"]["disposition"] == "authoritative", "Chromium must remain browser authority")
require(by_id["nodejs-upstream"]["disposition"] == "authoritative-upstream", "Node.js must retain its own upstream authority")
require(by_id["electron-upstream"]["disposition"] == "authoritative-upstream", "Electron must retain its own upstream authority")
require(by_id["nodejs-owned-fork"]["disposition"] == "audit-required", "owned Node fork cannot be promoted without audit")
require(by_id["electron-owned-fork"]["disposition"] == "audit-required", "owned Electron fork cannot be promoted without audit")
fsa = data.get("fsa", {})
for key in ("automatic_merge", "automatic_source_promotion", "execute_unreviewed_lifecycle_scripts"):
    require(fsa.get(key) is False, f"FSA safety gate {key} must remain false")
bdfs = data.get("bdfs", {})
require(bdfs.get("namespace") == "BDFS-blended-unified-namespace", "BDFS blended namespace is the only artifact namespace")
require(bdfs.get("digest_alone_confers_trust") is False, "digest alone cannot confer trust")
require(bdfs.get("automatic_trust_promotion") is False, "BDFS trust promotion must remain explicit")
security = data.get("security", {})
for key in ("device_mutation", "firmware_flash", "verified_boot_signing", "production_release",
            "node_privileged_service_default", "unreviewed_preload_bridge_allowed",
            "shared_browser_profile_secrets"):
    require(security.get(key) is False, f"security gate {key} must remain false")
for key in ("electron_renderer_sandbox_required", "electron_context_isolation_required"):
    require(security.get(key) is True, f"Electron security requirement {key} must remain true")
require(security.get("electron_node_integration_default") is False, "Electron renderer Node integration must be disabled by default")
gates = data.get("qualification_gates", [])
require(len(gates) >= 10 and len(gates) == len(set(gates)), "qualification gates must be complete and unique")
require(schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema", "schema must use JSON Schema 2020-12")
require("components" in schema.get("required", []), "schema must require components")
print(f"Validated Chromium technology convergence: {len(components)} components, {len(gates)} qualification gates, independent Chromium/Node/Electron authorities, FSA/BDFS and security boundaries.")
