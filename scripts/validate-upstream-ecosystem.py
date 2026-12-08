#!/usr/bin/env python3
"""Validate Chromium/GoogleChrome/ChromeOS upstream ecosystem boundaries."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "upstream-ecosystem.json"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


try:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read valid upstream ecosystem registry: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected upstream ecosystem schema or project")

policy = data.get("policy", {})
for key in ("automatic_build", "automatic_install", "automatic_device_mutation",
            "automatic_vboot_or_firmware_signing", "automatic_release"):
    if policy.get(key) is not False:
        fail(f"{key} must remain false")
if policy.get("organization_crawling") != "disabled-unbounded-org-ingestion":
    fail("unbounded organization crawling must remain disabled")
if policy.get("source_checkout") != "manual-explicit-allowlist-only":
    fail("source checkout must remain explicit and allowlisted")
if policy.get("unverified_source_state") != "quarantined":
    fail("unverified sources must remain quarantined")
if policy.get("immutable_revision_required_for_build") is not True:
    fail("build inputs must require immutable revisions")

authority = data.get("authority", {})
if authority.get("chromium_browser_source") != "https://chromium.googlesource.com/chromium/src":
    fail("canonical Chromium source authority changed")
if authority.get("chromiumos_manifest") != "https://chromium.googlesource.com/chromiumos/manifest":
    fail("canonical ChromiumOS manifest authority changed")

orgs = data.get("organizations", [])
org_ids = {item.get("id") for item in orgs if isinstance(item, dict)}
if org_ids != {"chromium", "GoogleChrome", "chromeos"}:
    fail("registry must classify all three requested GitHub organizations")
if any(item.get("classification") not in (
    "organization-catalog-not-a-source-repository",
    "organization-catalog-not-a-single-product-source-of-truth",
    "organization-catalog-not-the-canonical-ChromiumOS-manifest",
) for item in orgs):
    fail("organization pages must not be classified as source repositories")

repos = data.get("repositories", [])
by_name = {item.get("full_name"): item for item in repos if isinstance(item, dict)}
required = {
    "chromium/chromium", "GoogleChrome/lighthouse",
    "GoogleChrome/chrome-extensions-samples", "chromeos/cros-codecs",
    "chromeos/chromeos.dev",
}
if set(by_name) != required:
    fail("repository allowlist differs from the reviewed seed set")
chromium = by_name["chromium/chromium"]
if chromium.get("classification") != "github-mirror-of-canonical-chromium-source":
    fail("chromium/chromium must remain classified as a mirror")
if chromium.get("canonical_source") != authority["chromium_browser_source"]:
    fail("Chromium GitHub mirror must point to canonical googlesource")
if chromium.get("ingestion") != "metadata-only-no-bulk-clone":
    fail("large Chromium mirror must not be bulk-cloned by this integration")
for repo in repos:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo.get("full_name", "")):
        fail("repository full_name must be owner/name")
    if repo.get("ingestion", "").startswith("automatic"):
        fail(f"{repo['full_name']}: automatic ingestion is not permitted")

print(f"Validated {len(orgs)} GitHub organization catalogs and {len(repos)} allowlisted repositories.")
