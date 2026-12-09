#!/usr/bin/env python3
"""Read-only, on-demand Chromium Dash active branch metadata intake."""
import argparse
import datetime
import hashlib
import json
import pathlib
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = "https://chromiumdash.appspot.com/fetch_milestones"
TIMEOUT_SECONDS = 20


def normalize_payload(payload):
    if not isinstance(payload, list) or not payload:
        raise ValueError("Chromium Dash response must be a non-empty JSON array")
    branches = []
    seen_milestones = set()
    seen_branch_numbers = set()
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise ValueError(f"record {index} must be an object")
        milestone = item.get("milestone")
        branch = item.get("chromium_branch")
        phase = item.get("schedule_phase")
        if isinstance(milestone, bool) or not isinstance(milestone, int) or milestone < 1:
            raise ValueError(f"record {index} has an invalid milestone")
        if not isinstance(branch, (str, int)) or not re.fullmatch(r"[0-9]+", str(branch)):
            raise ValueError(f"record {index} has an invalid chromium_branch")
        if not isinstance(phase, str) or not phase.strip():
            raise ValueError(f"record {index} has an invalid schedule_phase")
        branch = str(branch)
        if milestone in seen_milestones:
            raise ValueError(f"duplicate milestone: {milestone}")
        if branch in seen_branch_numbers:
            raise ValueError(f"duplicate Chromium branch number: {branch}")
        seen_milestones.add(milestone)
        seen_branch_numbers.add(branch)
        normalized = {
            "milestone": milestone,
            "branch_number": branch,
            "branch_ref": f"refs/branch-heads/{branch}",
            "schedule_phase": phase,
        }
        if "schedule_active" in item:
            if not isinstance(item["schedule_active"], bool):
                raise ValueError(f"record {index} has a non-boolean schedule_active")
            normalized["schedule_active"] = item["schedule_active"]
        branches.append(normalized)
    return branches


def validate_snapshot(snapshot):
    errors = []
    if not isinstance(snapshot, dict) or snapshot.get("schema_version") != 1:
        return ["snapshot must be a schema_version 1 object"]
    source = snapshot.get("source")
    if not isinstance(source, dict):
        errors.append("source must be an object")
        source = {}
    if source.get("endpoint") != ENDPOINT:
        errors.append("source.endpoint must be the Chromium Dash milestones API")
    if source.get("query") != "num={n}&only_branched=true&only_active=true":
        errors.append("source.query must identify the active, branched milestone query")
    digest = snapshot.get("raw_payload_sha256", "")
    if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        errors.append("raw_payload_sha256 must be a SHA-256 hex digest")
    branches = snapshot.get("branches")
    if not isinstance(branches, list) or not branches:
        errors.append("branches must be a non-empty list")
    else:
        try:
            raw_like = []
            for item in branches:
                if not isinstance(item, dict):
                    raise ValueError("branch records must be objects")
                raw_like.append({
                    "milestone": item.get("milestone"),
                    "chromium_branch": item.get("branch_number"),
                    "schedule_phase": item.get("schedule_phase"),
                    **({"schedule_active": item["schedule_active"]} if "schedule_active" in item else {}),
                })
            rebuilt = normalize_payload(raw_like)
            for expected, actual in zip(rebuilt, branches):
                if expected != actual:
                    errors.append("branch_ref must match refs/branch-heads/{branch_number}")
                    break
        except (AttributeError, ValueError) as exc:
            errors.append(f"invalid branch records: {exc}")
    fetched_at = snapshot.get("fetched_at")
    if not isinstance(fetched_at, str) or not fetched_at:
        errors.append("fetched_at is required")
    else:
        try:
            datetime.datetime.fromisoformat(fetched_at.replace("Z", "+00:00"))
        except ValueError:
            errors.append("fetched_at must be an ISO-8601 timestamp")
    return errors


def fetch_snapshot(num):
    if num < 1 or num > 500:
        raise ValueError("--num must be between 1 and 500")
    query = urllib.parse.urlencode({
        "num": str(num),
        "only_branched": "true",
        "only_active": "true",
    })
    url = f"{ENDPOINT}?{query}"
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "chromiumos-stage3-release-intake/1"},
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        raw = response.read()
    payload = json.loads(raw.decode("utf-8"))
    branches = normalize_payload(payload)
    snapshot = {
        "schema_version": 1,
        "source": {
            "endpoint": ENDPOINT,
            "query": "num={n}&only_branched=true&only_active=true",
        },
        "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "raw_payload_sha256": hashlib.sha256(raw).hexdigest(),
        "branches": branches,
    }
    errors = validate_snapshot(snapshot)
    if errors:
        raise ValueError("; ".join(errors))
    return snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--num", type=int, default=100, help="maximum active branched milestones to request (1..500)")
    parser.add_argument("--output", type=pathlib.Path, help="optional path for the normalized JSON snapshot")
    parser.add_argument("--input", type=pathlib.Path, help="validate an existing normalized snapshot instead of fetching")
    args = parser.parse_args()
    try:
        if args.input:
            snapshot = json.loads(args.input.read_text(encoding="utf-8"))
            errors = validate_snapshot(snapshot)
            if errors:
                for error in errors:
                    print(f"ERROR: {error}", file=sys.stderr)
                return 1
        else:
            snapshot = fetch_snapshot(args.num)
        rendered = json.dumps(snapshot, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        print(f"Validated {len(snapshot['branches'])} Chromium Dash branch records", file=sys.stderr)
        return 0
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, urllib.error.URLError, ValueError) as exc:
        print(f"ERROR: Chromium Dash intake failed closed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
