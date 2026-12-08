#!/usr/bin/env python3
"""Validate owned Chromium repository discovery and Qt/KDE desktop integration contracts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load(path):
    with (ROOT / path).open(encoding="utf-8") as stream:
        return json.load(stream)

def main():
    inventory = load("integrations/owned-chromium-repositories.json")
    desktop = load("integrations/desktop-session-engines.json")
    qt = load("integrations/qt-source-engines.json")
    kde = load("integrations/kde-source-engines.json")

    assert inventory["owner"] == "Interested-Deving-1896"
    assert len(inventory["repositories"]) >= 100
    assert inventory["policy"]["search_match_means_dependency"] is False
    assert inventory["policy"]["automatic_clone"] is False
    assert inventory["policy"]["automatic_build"] is False
    names = {item["full_name"] for item in inventory["repositories"]}
    assert "Interested-Deving-1896/chromiumos-stage3" in names
    assert "Interested-Deving-1896/chromium" in names

    assert desktop["policy"]["build_from_these_repositories"] is False
    assert desktop["policy"]["run_upstream_installers"] is False
    assert desktop["policy"]["install_into_chromiumos_image"] is False
    projects = {item["id"]: item for item in desktop["repositories"]}
    assert set(projects) == {"union", "chromeos-session", "ChromeOS-kde", "Chrome-OS-kde"}
    for project in projects.values():
        assert re.fullmatch(r"[0-9a-f]{40}", project["observed_head"])
    assert projects["chromeos-session"]["status"] == "quarantined-security-findings"
    assert projects["ChromeOS-kde"]["status"] == "metadata-pinned-no-installer-execution"
    assert projects["Chrome-OS-kde"]["status"] == "historical-reference-no-install"
    assert projects["union"]["status"] == "metadata-pinned-not-built"

    expected = {
        "chromium-browser-git-source-to-qt",
        "chromiumos-git-source-to-qt",
        "chromium-browser-git-source-to-kde",
        "chromiumos-git-source-to-kde",
    }
    assert set(desktop["pipeline_consumers"]) == expected
    assert "union" in desktop["pipeline_consumers"]["chromium-browser-git-source-to-qt"]
    assert "ChromeOS-kde" in desktop["pipeline_consumers"]["chromiumos-git-source-to-kde"]
    for contract in (qt, kde):
        assert contract["desktop_session_integration_registry"] == "integrations/desktop-session-engines.json"
        assert contract["policy"]["automatic_build"] is False
        assert contract["policy"]["automatic_install"] is False
    print(f"Validated {len(inventory['repositories'])} owned Chromium/ChromiumOS search results and 4 desktop integration references across 4 Qt/KDE pipelines.")

if __name__ == "__main__":
    main()
