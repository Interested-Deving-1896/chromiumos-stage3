#!/usr/bin/env python3
"""Validate the Qt-first Chromium Web Platform policy and its safety boundaries."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "integrations" / "qt-first-chromium-web-platform.json"
SCHEMA = ROOT / "schemas" / "qt-first-chromium-web-platform.schema.json"
DOC = ROOT / "docs" / "qt-first-chromium-web-platform.md"


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


try:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    doc = DOC.read_text(encoding="utf-8")
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read contract inputs: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected schema version or project")
if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
    fail("schema must use JSON Schema 2020-12")

policy = data.get("policy", {})
for key in ("automatic_source_refresh", "automatic_build", "automatic_install",
            "automatic_runtime", "automatic_device_mutation",
            "automatic_firmware_flash", "automatic_vboot_signing"):
    if policy.get(key) is not False:
        fail(f"{key} must remain false")
if policy.get("default_frontend") != "qt6-qml-qtquick-kde-frameworks6-kde-union":
    fail("Qt/QML/KDE Union must be the default Stage3 frontend")
if policy.get("web_platform_authority") != "chromium-blink":
    fail("Blink must remain the web-platform authority")
if policy.get("javascript_authority") != "chromium-v8":
    fail("V8 must remain the JavaScript authority")
if policy.get("web_content_rendering") != "blink-skia-cc-viz-chromium-gpu-process":
    fail("Chromium content rendering path must remain authoritative")
if policy.get("desktop_compositor") != "plasma-kwin":
    fail("Plasma/KWin must remain the desktop compositor")

components = data.get("components", [])
by_id = {item.get("id"): item for item in components if isinstance(item, dict)}
required = {"qt6-qml-qtquick", "blink", "v8", "chromium-skia-cc-viz-gpu",
            "qt-webengine", "kde-union-engine", "plasma-kwin"}
if set(by_id) != required:
    fail("component registry must define the seven required architecture owners")
if "html-css-dom-web-standards" not in by_id["qt6-qml-qtquick"].get("must_not_own", []):
    fail("QML must not own or reimplement the web platform")
if "web-engine" not in by_id["kde-union-engine"].get("must_not_own", []):
    fail("KDE Union must not become a web engine")
if "gpu-compositor" not in by_id["kde-union-engine"].get("must_not_own", []):
    fail("KDE Union must not become a GPU compositor")

audit = data.get("qt_webengine_upstream_audit", {})
for key in ("canonical_commit", "fork_commit", "merge_base",
            "canonical_chromium_submodule_commit", "fork_chromium_submodule_commit"):
    if not re.fullmatch(r"[0-9a-f]{40}", audit.get(key, "")):
        fail(f"{key} must be an immutable 40-character commit")
if audit.get("canonical_compare_ahead_by") != 655 or audit.get("canonical_compare_behind_by") != 0:
    fail("Qt WebEngine upstream comparison snapshot changed; refresh the audited evidence")
if audit.get("merge_base") != audit.get("fork_commit"):
    fail("recorded fork head must remain the observed merge base")
if audit.get("canonical_chromium_base") != "146.0.7680.216":
    fail("canonical Qt WebEngine Chromium base snapshot changed")
if audit.get("fork_chromium_base") != "134.0.6998.208":
    fail("owned Qt WebEngine fork Chromium base snapshot changed")
if audit.get("fork_security_patch_level") != "139.0.7258.67":
    fail("owned Qt WebEngine fork security patch snapshot changed")
if audit.get("disposition") != "refresh-required-review-branch-only-no-force-push-no-build":
    fail("stale Qt WebEngine fork must remain blocked pending review")

for key in ("compatibility_tuple", "hard_gates", "qualification_profiles", "explicit_non_goals"):
    if not isinstance(data.get(key), list) or not data[key]:
        fail(f"{key} must be a non-empty list")

mapping = data.get("pipeline_mapping", {})
if "qt-webengine" not in mapping.get("chromium-browser-git-source-to-qt", []):
    fail("Qt WebEngine must be the preferred Qt browser embedding integration")
if "blink" not in mapping.get("chromium-web-platform", []):
    fail("Blink must remain mapped as the web-platform implementation")
if "kde-union-engine" not in mapping.get("chromium-browser-git-source-to-kde", []):
    fail("KDE Union must integrate the KDE browser frontend")
for forbidden in ("qmlweb", "qtcef"):
    if any(forbidden in item for values in mapping.values() for item in values):
        fail(f"{forbidden} must not be enabled as a browser engine")

for marker in ("Blink remains authoritative", "Qt Quick/QML renders product UI",
               "655 commits ahead", "Do not force-update the existing fork branch",
               "Source inspection and metadata validation"):
    if marker not in doc:
        fail(f"architecture document missing required boundary: {marker}")

print("Validated Qt-first Stage3 UI policy, Blink/V8/Skia ownership, Qt WebEngine source tuple, KDE Union boundaries and safety gates.")
