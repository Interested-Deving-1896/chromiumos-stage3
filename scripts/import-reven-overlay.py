#!/usr/bin/env python3
"""Read-only, reproducible intake for the ChromiumOS Stage3 reven board overlay.

The official ChromiumOS board overlay is the only source of board-overlay files.
Brunch is sampled as a compatibility reference; its framework files are never
merged into the board overlay. ChromiumDash is queried for serving-build metadata
only. No recovery images or release binaries are downloaded or executed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "integrations/reven-overlay-import.json"
MAX_RESPONSE_BYTES = 128 * 1024 * 1024
USER_AGENT = "chromiumos-stage3-reven-overlay-intake/1.0"


def request_bytes(url: str, *, accept: str = "application/json") -> bytes:
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    token = os.environ.get("GITHUB_TOKEN")
    if url.startswith("https://api.github.com/") and token:
        headers["Authorization"] = f"Bearer {token}"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    request = urllib.request.Request(url, headers=headers)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                data = response.read(MAX_RESPONSE_BYTES + 1)
            if len(data) > MAX_RESPONSE_BYTES:
                raise ValueError(f"response exceeds {MAX_RESPONSE_BYTES} bytes: {url}")
            return data
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            retry_after = error.headers.get("Retry-After")
            delay = int(retry_after) if retry_after and retry_after.isdigit() else 2 ** attempt
            time.sleep(min(delay, 15))
    raise RuntimeError(f"unreachable retry state for {url}")


def request_json(url: str) -> dict:
    return json.loads(request_bytes(url).decode("utf-8"))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def milestone_from_tag(tag: str) -> int | None:
    match = re.search(r"(?:^|[^a-z])r(\d+)(?:[^0-9]|$)", tag, re.IGNORECASE)
    return int(match.group(1)) if match else None


def collect_version_records(node, path: str = "$") -> list[dict]:
    """Collect version leaves without assuming one channel/model is canonical."""
    records: list[dict] = []
    if isinstance(node, dict):
        if isinstance(node.get("version"), (str, int, float)):
            record = {"path": path, "version": str(node["version"])}
            chrome_version = node.get("chromeVersion")
            if isinstance(chrome_version, (str, int, float)):
                record["chrome_version"] = str(chrome_version)
                match = re.match(r"^(\d+)\.", str(chrome_version))
                if match:
                    record["chrome_milestone"] = int(match.group(1))
            for field in ("board", "model", "channel", "device", "milestone"):
                if field in node and isinstance(node[field], (str, int, float)):
                    record[field] = str(node[field])
            channel_match = re.search(r"\.serving(Stable|Beta|Dev|Canary|Ltc|Ltr)$", path)
            if channel_match and "channel" not in record:
                record["channel"] = channel_match.group(1).lower()
            path_parts = path.split(".")
            if "model" not in record and len(path_parts) >= 3:
                serving_index = next(
                    (i for i, part in enumerate(path_parts) if part.startswith("serving")),
                    None,
                )
                if serving_index is not None and serving_index >= 2 and path_parts[serving_index - 2] == "models":
                    record["model"] = path_parts[serving_index - 1]
            records.append(record)
        for key, value in node.items():
            records.extend(collect_version_records(value, f"{path}.{key}"))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            records.extend(collect_version_records(value, f"{path}[{index}]"))
    return records


def numeric_chrome_milestone(records: list[dict]) -> int | None:
    """Return the browser milestone, never the unrelated platform build number."""
    milestones = []
    for record in records:
        if isinstance(record.get("chrome_milestone"), int):
            milestones.append(record["chrome_milestone"])
            continue
        match = re.match(r"^R(\d+)(?:-|\.)", record["version"], re.IGNORECASE)
        if match:
            milestones.append(int(match.group(1)))
    return max(milestones) if milestones else None


def find_board_payload(payload, board: str):
    """Find a board in both keyed maps and list-shaped ChromiumDash payloads."""
    if isinstance(payload, dict):
        for key, value in payload.items():
            if key.lower() == board.lower() and isinstance(value, (dict, list)):
                return value
        if str(payload.get("board", "")).lower() == board.lower():
            return payload
        # ChromiumDash has used nested wrappers as well as keyed maps.
        # Recurse through all values so wrapper names do not become schema assumptions.
        for value in payload.values():
            found = find_board_payload(value, board)
            if found is not None:
                return found
        return None
    if isinstance(payload, list):
        matches = [
            item for item in payload
            if isinstance(item, dict)
            and str(item.get("board", "")).lower() == board.lower()
        ]
        if matches:
            return matches
        for item in payload:
            found = find_board_payload(item, board)
            if found is not None:
                return found
    return None


def list_archive_members(data: bytes) -> list[str]:
    import io

    names: list[str] = []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for member in archive.getmembers():
            name = PurePosixPath(member.name)
            if name.is_absolute() or ".." in name.parts:
                raise ValueError(f"unsafe path in upstream archive: {member.name}")
            if member.isfile():
                names.append(str(name))
    return sorted(names)


def validate_overlay_files(names: list[str]) -> bool:
    required_suffixes = (
        "README.md",
        "toolchain.conf",
        "profiles/base/parent",
        "metadata/layout.conf",
    )
    return all(
        any(name == suffix or name.endswith("/" + suffix) for name in names)
        for suffix in required_suffixes
    )


def git_remote_head(repository: str, ref: str) -> str:
    result = subprocess.run(
        ["git", "ls-remote", repository, ref],
        check=True, capture_output=True, text=True, timeout=60,
    )
    rows = [line.split() for line in result.stdout.splitlines() if line.strip()]
    if not rows or not re.fullmatch(r"[0-9a-f]{40}", rows[0][0]):
        raise ValueError(f"could not resolve immutable source commit for {ref}")
    return rows[0][0]


def git_remote_matching_refs(repository: str, ref_prefix: str) -> list[dict]:
    result = subprocess.run(
        ["git", "ls-remote", "--heads", repository, ref_prefix + "*"],
        check=True, capture_output=True, text=True, timeout=60,
    )
    refs = []
    for line in result.stdout.splitlines():
        fields = line.split()
        if len(fields) == 2 and re.fullmatch(r"[0-9a-f]{40}", fields[0]):
            refs.append({"commit": fields[0], "ref": fields[1]})
    return sorted(refs, key=lambda item: item["ref"])


def release_branch_for_stable(server: dict) -> str:
    stable = next(
        (record for record in server["version_records"]
         if record.get("channel") == "stable"),
        None,
    )
    if stable is None or server.get("stable_chrome_milestone") is None:
        raise ValueError("cannot derive a release branch without a Stable serving record")
    platform_match = re.match(r"^(\\d+)\\.", stable["version"])
    if not platform_match:
        raise ValueError(f"unrecognized Stable platform version: {stable['version']}")
    return (
        f"release-R{server['stable_chrome_milestone']}-"
        f"{platform_match.group(1)}.B"
    )


def verify_release_branch(contract: dict, server: dict) -> dict:
    branch = release_branch_for_stable(server)
    ref = f"refs/heads/{branch}"
    kernel_refs = git_remote_matching_refs(contract["kernel_repository"], ref)
    if not kernel_refs:
        raise ValueError(f"kernel repository has no matching refs for {branch}")
    manifest_commit = git_remote_head(contract["manifest_repository"], ref)
    overlay_commit = git_remote_head(
        contract["official_overlay"]["repository"], ref
    )
    return {
        "branch": branch,
        "stable_platform_version": next(
            record["version"] for record in server["version_records"]
            if record.get("channel") == "stable"
        ),
        "kernel_refs": kernel_refs,
        "manifest_commit": manifest_commit,
        "board_overlay_commit": overlay_commit,
    }


def fetch_official_overlay(contract: dict, output_dir: Path) -> dict:
    source = contract["official_overlay"]
    commit = git_remote_head(source["repository"], source["ref"])
    archive_url = (
        source["repository"].rstrip("/")
        + "/+archive/" + commit + "/" + source["path"] + ".tar.gz"
    )
    archive = request_bytes(archive_url, accept="application/gzip")
    names = list_archive_members(archive)
    valid = validate_overlay_files(names)
    if not valid:
        raise ValueError(
            "official reven overlay is missing required files: README.md, toolchain.conf, profiles/base/parent, metadata/layout.conf"
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "overlay-reven.tar.gz").write_bytes(archive)
    return {
        "repository": source["repository"],
        "ref": source["ref"],
        "commit": commit,
        "archive_sha256": sha256(archive),
        "files": names,
        "required_contract_files_present": valid,
    }


def fetch_server_builds(contract: dict) -> dict:
    source = contract["chromiumos_serving_builds"]
    payload = request_json(source["url"])
    board = find_board_payload(payload, source["board_key"])
    records = collect_version_records(board) if board is not None else []
    return {
        "source": source["url"],
        "payload_shape": type(payload).__name__,
        "top_level_keys": sorted(payload.keys()) if isinstance(payload, dict) else [],
        "builds_keys": sorted(payload.get("builds", {}).keys()) if isinstance(payload, dict) and isinstance(payload.get("builds"), dict) else [],
        "payload_preview": json.dumps(payload, sort_keys=True)[:4000],
        "board_found": board is not None,
        "version_records": records,
        "stable_chrome_milestone": max(
            (record["chrome_milestone"] for record in records
             if record.get("channel") == "stable" and isinstance(record.get("chrome_milestone"), int)),
            default=None,
        ),
    }


def fetch_sebanc_release(contract: dict) -> dict:
    source = contract["sebanc_compatibility"]
    release = request_json(source["release_api"])
    source_commit = request_json("https://api.github.com/repos/sebanc/brunch/commits/main")
    assets = release.get("assets", [])
    asset = next(
        (item for item in assets if item.get("name", "").endswith(".tar.gz")),
        None,
    )
    digest = None
    if asset:
        digest = asset.get("digest")
        if digest and digest.startswith("sha256:"):
            digest = digest.split(":", 1)[1]
        else:
            digest = None
    return {
        "repository": source["release_repository"],
        "source_repository": source["source_repository"],
        "source_commit": source_commit.get("sha", ""),
        "source_commit_url": source_commit.get("html_url", ""),
        "tag": release.get("tag_name", ""),
        "published_at": release.get("published_at", ""),
        "milestone": milestone_from_tag(release.get("tag_name", "")),
        "asset_name": asset.get("name") if asset else None,
        "asset_sha256": digest,
    }


def build_report(contract: dict, overlay: dict, server: dict, sebanc: dict, build_target: dict | None) -> dict:
    server_milestone = server["stable_chrome_milestone"]
    brunch_milestone = sebanc["milestone"]
    if not server["board_found"] or not server["version_records"]:
        status = "source_unavailable"
        reason = (
            "ChromiumDash did not return a parseable reven serving-build record."
        )
    elif server_milestone is None or brunch_milestone is None:
        status = "review_required"
        reason = (
            "Could not normalize the Stable Chrome milestone and Brunch milestone; "
            "human reconciliation is required."
        )
    elif server_milestone == brunch_milestone:
        status = "aligned"
        channels = {}
        for record in server["version_records"]:
            channel = record.get("channel")
            milestone = record.get("chrome_milestone")
            if channel and isinstance(milestone, int):
                channels[channel] = max(channels.get(channel, 0), milestone)
        newer = [
            f"{channel.title()} M{milestone}"
            for channel, milestone in sorted(channels.items())
            if channel != "stable" and milestone > server_milestone
        ]
        newer_note = (
            " Other channels are newer (" + ", ".join(newer)
            + ") and are not covered by this Stable comparison."
            if newer else ""
        )
        reason = (
            f"ChromeOS Flex Stable M{server_milestone} matches Brunch tag "
            f"milestone r{brunch_milestone}; this is Stable-channel metadata "
            f"alignment only, not board qualification.{newer_note}"
        )
    else:
        status = "review_required"
        reason = (
            f"Serving-build metadata reports Chrome milestone M{server_milestone}, while "
            f"the latest Brunch release tag is r{brunch_milestone}; inspect "
            "channel/model records and compatibility before adopting either."
        )
    return {
        "schema_version": 1,
        "board": contract["board"],
        "observed_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "official_overlay": overlay,
        "chromiumos_serving_builds": server,
        "build_target": build_target,
        "sebanc_compatibility": sebanc,
        "reconciliation": {
            "status": status,
            "reason": reason,
            "automatic_promotion": False,
        },
        "policy": {
            "metadata_only": False,
            "upstream_code_executed": False,
            "device_or_firmware_mutated": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", type=Path, default=Path("reven-overlay-intake")
    )
    args = parser.parse_args()
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    try:
        overlay = fetch_official_overlay(contract, args.output_dir)
        server = fetch_server_builds(contract)
        sebanc = fetch_sebanc_release(contract)
        build_target = (
            verify_release_branch(contract, server)
            if server.get("stable_chrome_milestone") is not None else None
        )
        report = build_report(contract, overlay, server, sebanc, build_target)
    except (
        OSError, ValueError, KeyError, urllib.error.URLError,
        subprocess.SubprocessError, json.JSONDecodeError,
    ) as error:
        print(f"Reven overlay intake failed closed: {error}", file=sys.stderr)
        return 2
    (args.output_dir / "intake-report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    if report["reconciliation"]["status"] == "source_unavailable":
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
