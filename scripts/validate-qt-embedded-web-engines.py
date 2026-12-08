#!/usr/bin/env python3
"""Validate the Qt WebEngine, QtCef and QmlWeb integration contract."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "qt-embedded-web-engines.json"

def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

try:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read registry: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected schema or project")
policy = data.get("policy", {})
for key in ("automatic_clone", "automatic_build", "automatic_install",
            "automatic_browser_launch", "automatic_device_mutation",
            "automatic_firmware_flash", "automatic_vboot_or_firmware_signing"):
    if policy.get(key) is not False:
        fail(f"{key} must remain false")
if policy.get("unverified_source_state") != "quarantined":
    fail("unverified source must remain quarantined")

items = data.get("technologies")
expected = {"qt-webengine", "qtcef", "qmlweb"}
if not isinstance(items, list) or {x.get("id") for x in items if isinstance(x, dict)} != expected:
    fail("exactly the three requested technology records are required")
for item in items:
    if not isinstance(item, dict) or not re.fullmatch(r"[0-9a-f]{40}", item.get("observed_fork_revision", "")):
        fail("each technology must have an immutable 40-character revision")
    for key in ("role", "status", "license", "relationship"):
        if not item.get(key):
            fail(f"{item.get('id')}: missing {key}")
    for key in ("automatic_build", "automatic_install", "automatic_runtime"):
        if item.get(key) is not False:
            fail(f"{item.get('id')}: {key} must remain false")

by_id = {x["id"]: x for x in items}
qt = by_id["qt-webengine"]
if qt["status"] != "primary-integration-track-source-refresh-required":
    fail("Qt WebEngine must be the primary track but blocked on source refresh")
if qt["observed_chromium_base"] != "134.0.6998.208" or qt["observed_chromium_security_patch_level"] != "139.0.7258.67":
    fail("Qt WebEngine observed Chromium version/security patch metadata changed")
if by_id["qtcef"]["status"] != "quarantined-historical-reference-only":
    fail("QtCef must remain quarantined")
if by_id["qmlweb"]["status"] != "quarantined-legacy-experimental-reference-only":
    fail("QmlWeb must remain quarantined")
if "not-Qt-WebEngine" not in by_id["qmlweb"]["relationship"]:
    fail("QmlWeb must remain distinct from Qt WebEngine")

mapping = data.get("pipeline_mapping", {})
for engine in ("chromium-browser-git-source-to-qt", "chromiumos-git-source-to-qt",
               "chromium-browser-git-source-to-kde", "chromiumos-git-source-to-kde"):
    if mapping.get(engine) != ["qt-webengine"]:
        fail(f"{engine}: only Qt WebEngine may be the enabled Qt browser-engine track")
if mapping.get("qtcef") != ["historical-reference-only-no-enabled-pipeline"]:
    fail("QtCef must not be enabled in a pipeline")
if mapping.get("qmlweb") != ["experimental-qml-web-compatibility-only-no-enabled-pipeline"]:
    fail("QmlWeb must not be enabled as a browser engine")
print("Validated 3 Qt embedded-web technology records, source pins, pipeline roles and safety gates.")
