#!/usr/bin/env python3
"""Fail-closed validator for the ChromiumOS Stage3 release lifecycle contract."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_RECORD = ROOT / "integrations/chromiumos-release-lifecycle.json"


def validate(record):
    errors = []
    release = record.get("release", {})
    source = record.get("source_authority", {})
    channels = record.get("channels", {})
    promotion = record.get("promotion_policy", {})
    discovery = record.get("discovery_sources", {})
    safety = record.get("safety", {})

    if record.get("integration") != "chromiumos_release_lifecycle":
        errors.append("integration must be chromiumos_release_lifecycle")
    if release.get("product") != "ChromiumOS Stage3":
        errors.append("release.product must be ChromiumOS Stage3")
    if release.get("channel") not in (None, "stable", "beta", "dev", "canary"):
        errors.append("release.channel must be a known channel or null")
    if record.get("status") == "qualified":
        for key in ("version", "platform_version", "chrome_browser_version", "branch"):
            if not release.get(key):
                errors.append(f"qualified release requires release.{key}")
        if not isinstance(release.get("chrome_browser_milestone"), int):
            errors.append("qualified release requires a separately recorded Chrome browser milestone")
        if not release.get("board_targets"):
            errors.append("qualified release requires board_targets")
        if release.get("release_evidence", {}).get("status") != "qualified":
            errors.append("qualified release requires qualified release evidence")
    if release.get("upstream_channel") not in (None, "stable", "beta", "dev", "canary"):
        errors.append("release.upstream_channel must be a supported ChromeOS channel or null")
    if release.get("upstream_support_track") not in (None, "lts", "ltc"):
        errors.append("release.upstream_support_track must be LTS/LTC or null")
    if source.get("release_process_url") != "https://www.chromium.org/chromium-os/developer-library/reference/release/releases/":
        errors.append("source_authority.release_process_url must use the current ChromeOS Developer Library")
    for key in ("branch_guide_url", "commit_pipeline_url", "source_layout_url"):
        if not source.get(key):
            errors.append(f"source_authority.{key} is required")

    for key in ("manifest_revision_required", "full_project_lock_required",
                "local_manifest_and_include_closure_required"):
        if source.get(key) is not True:
            errors.append(f"source_authority.{key} must be true")
    if "DEPS" not in source.get("chromium_browser_dependency", ""):
        errors.append("Chromium browser consumption must be tied to the exact DEPS lock")
    if "not" not in source.get("chromium_dash_role", "").lower():
        errors.append("Chromium Dash must be explicitly excluded as ChromiumOS release authority")

    if channels.get("stage3_channel_policy") != "independent-downstream-release-trains":
        errors.append("Stage3 channels must remain independent downstream release trains")
    if set(channels.get("channels", [])) != {"stable", "beta", "dev", "canary"}:
        errors.append("all four Stage3 channels must be explicitly represented")
    if set(channels.get("upstream_release_channels", [])) != {"stable", "beta", "dev", "canary"}:
        errors.append("upstream ChromeOS release channels must be explicitly represented")
    if set(channels.get("upstream_support_tracks", [])) != {"lts", "ltc"}:
        errors.append("upstream LTS and LTC support tracks must be represented separately")
    if channels.get("stage3_channel_mapping_for_lts_ltc") != "not-configured":
        errors.append("Stage3 must not imply LTS/LTC channel mappings that have not been designed")
    for key in ("same_artifact_promotion_only", "cross_channel_rebuild_requires_new_qualification"):
        if channels.get(key) is not True:
            errors.append(f"channels.{key} must be true")

    model = record.get("upstream_release_model", {})
    if model.get("platform_and_browser_versions_are_independent") is not True:
        errors.append("ChromeOS platform and Chrome browser versions must remain independent")
    if model.get("lts_interval_milestones") != 12:
        errors.append("upstream LTS cadence must retain the documented 12-milestone interval")
    if "even-numbered" not in model.get("stable_release_cadence", ""):
        errors.append("upstream stable cadence must preserve the even-milestone rule")
    pipeline = model.get("commit_pipeline", [])
    for required_stage in ("CQ dry-run", "full CQ", "release-Canary"):
        if not any(required_stage in stage for stage in pipeline):
            errors.append(f"upstream commit pipeline must include {required_stage}")
    if model.get("stage3_adoption") != "reference-only-until-explicit-downstream-policy":
        errors.append("upstream ChromeOS cadence must remain reference-only for Stage3")
    gates = record.get("qualification_gates", [])
    if len(gates) < 12 or len(set(gates)) != len(gates):
        errors.append("at least twelve unique qualification gates are required")
    if promotion.get("require_all_gates") is not True:
        errors.append("all qualification gates must be required")
    for key in ("automatic_channel_promotion", "automatic_release_publication",
                "automatic_update_rollout", "automatic_firmware_flash",
                "automatic_vboot_signing", "production_keys_access", "device_mutation"):
        if promotion.get(key) is not False:
            errors.append(f"promotion_policy.{key} must remain false")

    dash = discovery.get("chromium_dash_branches", {})
    if dash.get("scope") != "chromium-browser-only" or dash.get("automatic_polling") is not False:
        errors.append("Chromium Dash must remain browser-only and non-polling")
    group = discovery.get("chromium_dev_group", {})
    if group.get("automatic_mailbox_access") is not False or group.get("automatic_policy_override") is not False:
        errors.append("Chromium-dev is evidence/discovery only; mailbox access and policy override are forbidden")

    for key in ("source_checkout", "build_execution", "package_installation",
                "device_mutation", "firmware_operation", "verified_boot_signing",
                "production_release"):
        if safety.get(key) is not False:
            errors.append(f"safety.{key} must remain false")
    if safety.get("fail_closed_on_missing_or_conflicting_evidence") is not True:
        errors.append("missing or conflicting evidence must fail closed")
    return errors


def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RECORD
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read ChromiumOS release lifecycle record: {exc}", file=sys.stderr)
        return 2
    errors = validate(record)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"ChromiumOS release lifecycle contract valid: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
