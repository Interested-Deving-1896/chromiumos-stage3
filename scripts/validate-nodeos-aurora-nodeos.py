#!/usr/bin/env python3
"""Validate NodeOS/Aurora Stage3 integration policy and immutable inventory."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "nodeos-aurora-nodeos.json"
SCHEMA = ROOT / "schemas" / "nodeos-aurora-nodeos.schema.json"

def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

try:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read NodeOS/Aurora contract inputs: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected schema version or project")
if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
    fail("schema must use JSON Schema 2020-12")

authority = data.get("authority", {})
for key in (
    "nodeos_replaces_chromiumos_platform", "aurora_replaces_stage3_product_ui",
    "automatic_clone", "automatic_npm_install", "npm_lifecycle_scripts",
    "automatic_build", "automatic_boot", "automatic_install", "automatic_runtime",
    "host_filesystem_access", "host_network_access", "device_mutation",
    "firmware_flash", "vboot_signing",
):
    if authority.get(key) is not False:
        fail(f"{key} must remain false")
if authority.get("unqualified_state") != "reference-only":
    fail("unqualified components must remain reference-only")
if authority.get("default_product_ui") != "qt6-qml-kde-plasma6-kde-union":
    fail("Qt/QML/KDE Union must remain the default Stage3 product UI")

repos = data.get("repositories", [])
names = [item.get("name") for item in repos if isinstance(item, dict)]
if len(names) != len(repos) or len(names) != len(set(names)):
    fail("repository inventory must contain unique object records")
for item in repos:
    if not re.fullmatch(r"[0-9a-f]{40}", item.get("revision", "")):
        fail(f"{item.get('name')} must have a full immutable commit SHA")
by_name = {item["name"]: item for item in repos}
if by_name.get("NodeOS/NodeOS", {}).get("disposition") != "reference-only":
    fail("NodeOS must remain reference-only until modern compatibility and security gates pass")
if by_name.get("Interested-Deving-1896/aurora-NodeOS", {}).get("disposition") != "reference-only":
    fail("Aurora must remain a historical reference, not a Stage3 UI replacement")
aurora = by_name.get("Interested-Deving-1896/aurora-NodeOS", {})
if aurora.get("revision") != aurora.get("upstream_revision"):
    fail("sampled Aurora fork/upstream revisions must be recorded consistently")
if aurora.get("fork_comparison") != "sampled-master-identical-zero-ahead-zero-behind":
    fail("Aurora fork ancestry comparison must remain explicit")
boundaries = data.get("integration_boundaries", {})
if boundaries.get("qt_qml_kde_union") != "default-stage3-product-ui":
    fail("Qt/QML/KDE Union must remain the product UI authority")
if boundaries.get("chromium_web_content") != "blink-v8-skia-cc-viz":
    fail("Chromium must retain web content rendering authority")
if "reject-unreviewed-lifecycle-scripts" not in data.get("hard_gates", []):
    fail("npm lifecycle scripts must be explicitly gated")
if len(data.get("qualification_profiles", [])) < 6:
    fail("qualification profiles are incomplete")
print(f"Validated NodeOS/Aurora integration: {len(repos)} pinned repositories, fork comparison, Qt-first and Chromium authority, and fail-closed execution policy.")
