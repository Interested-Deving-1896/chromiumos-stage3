#!/usr/bin/env python3
"""Validate the declarative Chromium/ChromiumOS Git-source-to-Qt contracts."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "qt-source-engines.json"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


try:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read valid Qt source-engine registry: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected Qt source-engine registry schema or project")
policy = data.get("policy", {})
for key in ("automatic_build", "automatic_install", "automatic_device_mutation", "automatic_vboot_or_firmware_signing"):
    if policy.get(key) is not False:
        fail(f"{key} must remain false")
if policy.get("unverified_source_state") != "quarantined":
    fail("unverified sources must remain quarantined")

engines = data.get("engines")
expected = {"chromium-browser-git-source-to-qt", "chromiumos-git-source-to-qt"}
if not isinstance(engines, list) or {item.get("id") for item in engines if isinstance(item, dict)} != expected:
    fail("registry must contain exactly the Chromium Browser and ChromiumOS Qt engines")

expected_sources = {
    "chromium-browser-git-source-to-qt": "https://chromium.googlesource.com/chromium/src",
    "chromiumos-git-source-to-qt": "https://chromium.googlesource.com/chromiumos/manifest",
}
for engine in engines:
    if not isinstance(engine, dict):
        fail("engine entries must be objects")
    engine_id = engine.get("id")
    if engine.get("source", {}).get("canonical_url") != expected_sources.get(engine_id):
        fail(f"{engine_id}: unexpected canonical source URL")
    if engine.get("status") != "contract-only-no-source-build":
        fail(f"{engine_id}: source build must remain gated")
    if not engine.get("outputs") or not engine.get("safety"):
        fail(f"{engine_id}: outputs and safety boundaries are required")
    if engine_id == "chromium-browser-git-source-to-qt":
        qt = engine.get("qt_adapter", {})
        if qt.get("primary") != "Qt-WebEngine-matched-Chromium-snapshot":
            fail("Chromium Browser engine must use a matched Qt WebEngine snapshot")
        if qt.get("compatibility") != "Qt-WebEngine-release-controls-its-Chromium-version-and-patchset":
            fail("Qt WebEngine/Chromium compatibility contract is missing")
    if engine_id == "chromiumos-git-source-to-qt":
        qt = engine.get("qt_adapter", {})
        if qt.get("build_backend") != "canonical-ChromiumOS-repo-GN-Ninja-and-Portage-workflows":
            fail("ChromiumOS canonical build backend must be preserved")

refs = data.get("user_repository_references")
if not isinstance(refs, list) or len(refs) != 4:
    fail("expected four pinned user repository references")
for item in refs:
    if not re.fullmatch(r"[0-9a-f]{40}", item.get("revision", "")):
        fail(f"{item.get('repository')}: revision must be a full immutable commit SHA")
    if not item.get("role") or not item.get("status"):
        fail("repository references must declare role and status")

history = data.get("historical_references", [])
if not history or not any("DO NOT LAND" in item.get("reason", "") for item in history):
    fail("historical Chromium Qt WIP must remain explicitly quarantined")

print(f"Validated {len(engines)} Qt source-engine contracts and {len(refs)} pinned repository references.")
