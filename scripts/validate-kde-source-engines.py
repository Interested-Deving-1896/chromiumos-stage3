#!/usr/bin/env python3
"""Validate declarative Chromium/ChromiumOS Git-source-to-KDE contracts."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "integrations" / "kde-source-engines.json"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


try:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read valid KDE source-engine registry: {exc}")

if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected KDE source-engine registry schema or project")
policy = data.get("policy", {})
for key in ("automatic_build", "automatic_install", "automatic_device_mutation", "automatic_vboot_or_firmware_signing"):
    if policy.get(key) is not False:
        fail(f"{key} must remain false")
if policy.get("unverified_source_state") != "quarantined":
    fail("unverified sources must remain quarantined")

expected = {
    "chromium-browser-git-source-to-kde": "https://chromium.googlesource.com/chromium/src",
    "chromiumos-git-source-to-kde": "https://chromium.googlesource.com/chromiumos/manifest",
}
engines = data.get("engines")
if not isinstance(engines, list) or len(engines) != 2:
    fail("registry must contain exactly two KDE source engines")
if {item.get("id") for item in engines if isinstance(item, dict)} != set(expected):
    fail("unexpected KDE source-engine identifiers")

for engine in engines:
    engine_id = engine["id"]
    if engine.get("source", {}).get("canonical_url") != expected[engine_id]:
        fail(f"{engine_id}: unexpected canonical source URL")
    if engine.get("status") != "contract-only-no-source-build":
        fail(f"{engine_id}: source build must remain gated")
    if not engine.get("outputs") or not engine.get("safety"):
        fail(f"{engine_id}: outputs and safety boundaries are required")
    adapter = engine.get("kde_adapter", {})
    if adapter.get("desktop_stack") != "KDE-Plasma-6-and-KF6":
        fail(f"{engine_id}: KDE Plasma 6/KF6 contract is required")
    if engine_id == "chromium-browser-git-source-to-kde":
        if adapter.get("browser_engine") != "Qt-WebEngine-release-matched-Chromium-snapshot-and-patchset":
            fail("Chromium Browser KDE engine must retain Qt WebEngine snapshot matching")
    else:
        if adapter.get("native_build_authority") != "ChromiumOS-repo-GN-Ninja-Portage-and-board-workflows":
            fail("ChromiumOS native build authority must be preserved")
        session_policy = adapter.get("system_ui_policy", "")
        if "KDE-Plasma-6-is-the-intended-default-Stage3-downstream-session" not in session_policy:
            fail("KDE Plasma 6 must be the intended default Stage3 downstream session")
        if "Ash-remains-a-selectable-compatibility-session" not in session_policy:
            fail("Ash must remain selectable until feature parity and board qualification pass")

print(f"Validated {len(engines)} KDE source-engine contracts.")
