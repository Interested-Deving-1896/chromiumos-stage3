#!/usr/bin/env python3
"""Validate the pinned, metadata-only KPort integration contract."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "kport.json"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


try:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read KPort integration contract: {exc}")

item = data.get("integration", {})
if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected KPort integration schema or project")
if item.get("repository") != "https://github.com/Interested-Deving-1896/KPort":
    fail("unexpected KPort repository")
if not re.fullmatch(r"[0-9a-f]{40}", item.get("revision", "")):
    fail("KPort must be pinned to a full immutable commit SHA")
if item.get("license") != "MIT":
    fail("KPort license metadata must be recorded")
if item.get("status") != "pinned-reference-metadata-only":
    fail("KPort must remain metadata-only pending qualification")
for key in ("automatic_build", "automatic_install", "automatic_device_mutation", "automatic_vboot_or_firmware_signing"):
    if data.get("policy", {}).get(key) is not False:
        fail(f"{key} must remain false")
if "replacing-ChromiumOS-Portage-or-ebuild" not in item.get("excluded_scope", []):
    fail("KPort must not replace ChromiumOS Portage/eBuild")
if "building-or-publishing-ChromiumOS-images" not in item.get("excluded_scope", []):
    fail("KPort must not build ChromiumOS images")
if "BDFS" not in item.get("relationship", {}).get("bdfs", ""):
    fail("BDFS artifact provenance boundary is missing")
if item.get("namespace_target") != "BDFS Blended Unified Namespace":
    fail("KPort must use the BDFS Blended Unified Namespace")
exchange = item.get("bidirectional_bdfs_exchange", {})
for key in ("stage3_to_bdfs", "bdfs_to_stage3", "bdfs_to_kport", "kport_to_bdfs", "kport_to_stage3", "authority_rule"):
    if not exchange.get(key):
        fail(f"missing bidirectional BDFS/KPort exchange leg: {key}")

adapter = item.get("adapter", {})
if adapter.get("pull_request") != 101 or not re.fullmatch(r"[0-9a-f]{40}", adapter.get("revision", "")):
    fail("KPort BDFS adapter must be pinned to a draft PR revision")
if adapter.get("status") != "draft-adapter-pending-CI-and-review":
    fail("KPort BDFS adapter must remain review-gated")
for path in ("scripts/bdfs-namespace-bridge.py", "tests/test_bdfs_namespace_bridge.py"):
    if path not in adapter.get("paths", []):
        fail(f"missing KPort BDFS adapter path: {path}")
if "quarantined" not in adapter.get("directions", {}).get("kport_to_bdfs", ""):
    fail("KPort-originated metadata must remain quarantined")
if "eligible" not in adapter.get("directions", {}).get("bdfs_to_kport", ""):
    fail("KPort consumer must require eligible BDFS artifacts")

print("Validated pinned KPort metadata-only integration contract and peer adapter reference.")
