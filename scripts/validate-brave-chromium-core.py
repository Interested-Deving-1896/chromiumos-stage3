#!/usr/bin/env python3
"""Fail-closed policy checks for Brave Core integration."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "integrations/brave-chromium-core.json").read_text())
SCHEMA = json.loads((ROOT / "schemas/brave-chromium-core.schema.json").read_text())

assert SCHEMA["$schema"].endswith("2020-12/schema")
assert DATA["schema_version"] == 1
repos = DATA["repositories"]
up, fork = repos["upstream"], repos["owned_fork"]
assert up["repository"] == "brave/brave-core"
assert fork["repository"] == "Interested-Deving-1896/brave-core"
assert up["chromium_repository"] == fork["chromium_repository"]
assert up["package_version"] != fork["package_version"]
assert up["chromium_tag"] != fork["chromium_tag"]
assert DATA["discovery"]["ancestry_verified"] is False
assert DATA["discovery"]["fork_only_patch_inventory_complete"] is False
assert fork["origin_claim_conflicts_with_observed_upstream"] is True
profiles = DATA["profiles"]
assert profiles["chromium_browser_core"]["display_name"] == "Chromium-Core"
assert profiles["chromiumos_core"]["display_name"] == "ChromiumOS-Core"
assert profiles["chromium_browser_core"]["brave_core_enabled_by_default"] is False
assert profiles["chromiumos_core"]["brave_core_is_os_authority"] is False
for key in ("automatic_fork_reset", "automatic_force_push", "automatic_history_rewrite",
            "automatic_merge", "automatic_source_promotion", "execute_package_lifecycle_scripts",
            "execute_gclient_hooks", "run_upstream_builds_in_discovery", "install_browser",
            "device_mutation", "firmware_flash", "verified_boot_signing"):
    assert DATA["policy"][key] is False, key
for key in ("require_resolved_commit_locks", "require_fork_ancestry_audit",
            "require_patch_inventory", "require_license_and_security_gates",
            "require_reproducible_build_qualification"):
    assert DATA["policy"][key] is True, key
print("Brave Core integration contract: valid")
print("Chromium-Core and ChromiumOS-Core remain separate source authorities")
print("Brave Core remains an optional browser customization layer")
