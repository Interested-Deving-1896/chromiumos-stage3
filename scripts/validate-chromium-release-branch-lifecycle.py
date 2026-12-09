#!/usr/bin/env python3
"""Validate the Stage3 Chromium release-branch intake record (stdlib only)."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_RECORD = ROOT / "integrations/chromium-release-branch-lifecycle.json"


def validate(record):
    errors = []
    release = record.get("release", {})
    merge = record.get("merge_policy", {})
    components = release.get("components", {})
    announcement = release.get("announcement", {})
    stage3 = record.get("stage3_policy", {})
    automation = record.get("automation", {})

    for key in ("milestone", "branch_number", "chromium_branch_revision"):
        if key not in release or release[key] in ("", None):
            errors.append(f"release.{key} is required")
    for key in ("v8", "skia", "webrtc"):
        if not components.get(key):
            errors.append(f"release.components.{key} is required")
    dash = release.get("chromium_dash_observation")
    if dash is not None:
        expected_ref = f"refs/branch-heads/{release.get('branch_number', '')}"
        if dash.get("endpoint") != "https://chromiumdash.appspot.com/fetch_milestones":
            errors.append("Chromium Dash observation must use the documented milestones API")
        if dash.get("branch_ref") != expected_ref:
            errors.append("Chromium Dash branch_ref must match the announcement branch number")
        if not dash.get("schedule_phase") or not isinstance(dash.get("schedule_active"), bool):
            errors.append("Chromium Dash observation requires phase and boolean active state")
        if not dash.get("fetched_at") or not dash.get("workflow_run"):
            errors.append("Chromium Dash observation requires timestamp and workflow evidence")
        digest = dash.get("raw_payload_sha256", "")
        if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            errors.append("Chromium Dash observation requires a SHA-256 payload digest")
    if announcement.get("source_type") != "mailing-list-email":
        errors.append("announcement.source_type must identify a mailing-list email")
    if not announcement.get("source_file") or not announcement.get("date"):
        errors.append("announcement source_file and date are required")

    sequence = merge.get("sequence", [])
    if [item.get("step") for item in sequence] != [1, 2, 3, 4]:
        errors.append("merge_policy.sequence must contain ordered steps 1 through 4")
    if merge.get("minimum_canary_or_dev_hours") != 24:
        errors.append("merge policy must preserve the 24-hour Canary/Dev soak")
    if merge.get("issue_field") != "Merge-Request":
        errors.append("merge policy issue field must be Merge-Request")
    if str(merge.get("issue_field_value")) != str(release.get("milestone")):
        errors.append("Merge-Request value must match the release milestone")
    for key in ("approval_required",):
        if merge.get(key) is not True:
            errors.append(f"merge_policy.{key} must be true")
    for key in ("automatic_cherry_pick", "automatic_merge", "automatic_branch_promotion", "automatic_release_signing"):
        if merge.get(key) is not False:
            errors.append(f"merge_policy.{key} must remain false")

    for key in ("component_branches_are_alignment_metadata_not_source_pins",
                "require_exact_commit_locks_before_build",
                "require_provenance_and_qualification_before_promotion",
                "preserve_qt_qml_kde_product_ui",
                "preserve_blink_v8_skia_webrtc_chromium_authority"):
        if stage3.get(key) is not True:
            errors.append(f"stage3_policy.{key} must be true")
    for key in ("parse_gmail_mailbox", "poll_public_mailing_list_archive", "scheduled_branch_discovery"):
        if automation.get(key) is not False:
            errors.append(f"automation.{key} must remain false until explicitly implemented and reviewed")
    if automation.get("accept_manual_or_reviewed_intake") is not True or automation.get("fail_closed_on_missing_or_conflicting_fields") is not True:
        errors.append("automation must accept reviewed intake and fail closed")
    return errors


def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_RECORD
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read release record: {exc}", file=sys.stderr)
        return 2
    errors = validate(record)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Chromium release lifecycle record valid: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
