#!/usr/bin/env python3
"""Validate pinned ChromiumOS adjacent browser/platform references and Lacros lifecycle policy."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations/browser-platform-engines.json"
LACROS = ROOT / "integrations/lacros-lifecycle.json"
SHA = re.compile(r"^[0-9a-f]{40}$")
EXPECTED = {
    "chromex-linux-desktop-shell",
    "chromeos-linux-x11",
    "cros-firmware-builder",
    "chromeos-autostart",
    "linux-chromeos-kernel",
    "chromeos-linux-nixos",
}


def validate(registry, lacros):
    errors = []
    repos = {item.get("id"): item for item in registry.get("repositories", [])}
    if set(repos) != EXPECTED:
        errors.append("repository IDs do not match the six audited repositories")
    for item in repos.values():
        if not SHA.fullmatch(item.get("revision", "")):
            errors.append(f"{item.get('id')}: revision must be a full immutable SHA")
        if not item.get("url", "").startswith("https://github.com/Interested-Deving-1896/"):
            errors.append(f"{item.get('id')}: unexpected repository URL")
        if not item.get("status") or not item.get("risk"):
            errors.append(f"{item.get('id')}: missing status/risk")
    policy = registry.get("policy", {})
    for key in ("automatic_clone", "automatic_build", "automatic_install",
                "automatic_startup_command_execution", "automatic_kernel_activation",
                "automatic_firmware_flash", "automatic_vboot_or_firmware_signing",
                "device_mutation"):
        if policy.get(key) is not False:
            errors.append(f"policy {key} must remain false")
    by_id = repos
    if by_id.get("cros-firmware-builder", {}).get("status") != "security-quarantine-build-only-design-review-required":
        errors.append("firmware builder must remain quarantined")
    if by_id.get("chromeos-autostart", {}).get("status") != "security-quarantine-no-deployment":
        errors.append("ChromeOS AutoStart must remain quarantined")
    if by_id.get("linux-chromeos-kernel", {}).get("status") != "historical-and-board-specific-reference-quarantine":
        errors.append("downstream kernel must remain quarantined")
    if "ChromeOS-AutoStart-is-not-a-deployment-or-startup-engine" not in registry.get("explicit_exclusions", []):
        errors.append("ChromeOS AutoStart deployment exclusion missing")
    required_pipelines = {
        "chromium-browser-git-source-to-qt",
        "chromiumos-git-source-to-qt",
        "chromium-browser-git-source-to-kde",
        "chromiumos-git-source-to-kde",
        "chromiumos-firmware-design-review",
        "chromiumos-kernel-board-research",
        "chromiumos-startup-automation-security-review",
    }
    if set(registry.get("pipeline_roles", {})) != required_pipelines:
        errors.append("pipeline role mapping incomplete or unexpected")
    if lacros.get("status") != "deprecated-discontinued-unsupported":
        errors.append("Lacros must be recorded as deprecated/discontinued/unsupported")
    lp = lacros.get("policy", {})
    for key in ("enable_lacros", "set_lacros_availability", "deploy_lacros", "revive_lacros_as_stage3_default"):
        if lp.get(key) is not False:
            errors.append(f"Lacros policy {key} must remain false")
    if lp.get("preserve_native_ash_chrome_path") is not True:
        errors.append("native Ash/Chrome path must remain preserved")
    if not any("M128" in e.get("event", "") or "M128" in e.get("event", "") for e in lacros.get("chronology", [])):
        if not any("M128" in e.get("event", "") for e in lacros.get("chronology", [])):
            errors.append("Google M128 discontinuation milestone missing")
    if not any("deprecated" in e.get("event", "").lower() for e in lacros.get("chronology", [])):
        errors.append("current Chromium deprecation evidence missing")
    return errors


def main():
    registry = json.loads(REGISTRY.read_text())
    lacros = json.loads(LACROS.read_text())
    errors = validate(registry, lacros)
    if errors:
        raise SystemExit("\n".join(f"ERROR: {error}" for error in errors))
    print("Browser/platform and Lacros lifecycle contracts are valid.")


if __name__ == "__main__":
    main()
