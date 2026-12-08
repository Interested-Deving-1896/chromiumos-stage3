#!/usr/bin/env python3
"""Offline policy checks for the ChromiumOS Qt/QML/KDE downstream target."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

c = load("integrations/chromiumos-qt-qml-kde-downstream.json")
assert c["schema_version"] == 1
assert c["status"] == "architecture-contract-and-offline-validation"
assert c["source_scope"]["chromiumos"]["checkout_tool"] == "repo"
assert c["source_scope"]["chromium"]["checkout_tool"] == "depot_tools-fetch-and-gclient"
assert "complete-source-graph-is-imported" in c["source_scope"]["import_policy"]
assert c["downstream_defaults"]["desktop_session"] == "KDE-Plasma-6"
assert c["downstream_defaults"]["ui_framework"] == "Qt-6-and-QML"
assert c["downstream_defaults"]["application_framework"] == "KDE-Frameworks-6"
assert "KDE-Plasma-is-the-intended-default" in c["downstream_defaults"]["session_policy"]
profiles = {p["id"]: p for p in c["adaptation_profiles"]}
assert set(profiles) == {"qt-qml-kde-frontend", "qt-native-service-backend", "native-platform-preservation", "browser-and-web-runtime"}
native = profiles["native-platform-preservation"]["scope"]
for required in ("Linux-kernel", "drivers", "firmware", "verified-boot", "Portage-eBuild", "board-sysroots-and-toolchains"):
    assert required in native
for key, value in c["hard_boundaries"].items():
    assert value is True, f"Safety boundary must remain enabled: {key}"
s = load("schemas/chromiumos-source-snapshot.schema.json")
assert s["properties"]["source_kind"]["enum"] == ["chromiumos-repo-manifest", "chromium-deps-graph"]
assert "projects" in s["required"]
assert "provenance" in s["required"]
print("Qt/QML/KDE downstream target policy: valid")
print("Complete repo-manifest and Chromium DEPS source-lock model: valid")
print("Frontend/backend/native-platform adaptation boundaries: valid")
print("Safety and production-release gates: valid")
