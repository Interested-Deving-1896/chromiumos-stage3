#!/usr/bin/env python3
"""Validate the declarative Chromium headless automation contract."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "integrations/headless-chromium.json"
EXPECTED = {
    "chromium-headless-cdp",
    "puppeteer",
    "playwright",
    "headless-chrome-rust",
    "browserless-remote-browser",
}
PIPELINES = {
    "chromium-browser-git-source-to-qt",
    "chromiumos-git-source-to-qt",
    "chromium-browser-git-source-to-kde",
    "chromiumos-git-source-to-kde",
}


def validate(data):
    errors = []
    items = {item.get("id"): item for item in data.get("integrations", [])}
    if set(items) != EXPECTED:
        errors.append("integration IDs do not match the five expected headless components")
    if data.get("source_authority", {}).get("lkgr_ref_is_moving") is not True:
        errors.append("LKGR must be explicitly marked as a moving ref")
    if data.get("source_authority", {}).get("immutable_source_revision_required_for_build") is not True:
        errors.append("immutable Chromium revision must be required")
    arch = data.get("architecture", {})
    if arch.get("default_mode") != "unified-chrome-headless":
        errors.append("unified Chrome headless must be the default")
    if arch.get("legacy_headless_shell", {}).get("status") != "separate-standalone-binary":
        errors.append("legacy headless shell must be classified as a separate binary")
    pipelines = data.get("pipelines", {})
    if set(pipelines) != PIPELINES or any(v.get("enabled") is not False for v in pipelines.values()):
        errors.append("all four Qt/KDE consumer pipelines must exist and remain disabled")
    security = data.get("security", {})
    required_true = (
        "run_as_unprivileged_user", "browser_sandbox_required", "per_job_temporary_profile",
        "resource_limits_required", "job_timeout_required", "process_tree_cleanup_required",
    )
    for key in required_true:
        if security.get(key) is not True:
            errors.append(f"security.{key} must be true")
    required_false = (
        "disable_sandbox", "public_remote_debugging_endpoint", "cross_job_profile_reuse",
        "host_user_profile_access", "secret_access_from_page_context", "unverified_binary_download",
        "automatic_browser_install", "automatic_browser_launch", "automatic_device_mutation",
        "automatic_firmware_or_vboot_signing", "automatic_os_image_build_or_release",
    )
    for key in required_false:
        if security.get(key) is not False:
            errors.append(f"security.{key} must be false")
    if security.get("remote_debugging_bind") != "loopback-only-by-default":
        errors.append("CDP must bind to loopback by default")
    if data.get("validation", {}).get("runtime_smoke_test_enabled") is not False:
        errors.append("runtime smoke tests must remain disabled in this contract-only phase")
    return errors


def main():
    data = json.loads(CONTRACT.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        raise SystemExit("\n".join(errors))
    print("Chromium headless automation contract: valid (runtime disabled)")


if __name__ == "__main__":
    main()
