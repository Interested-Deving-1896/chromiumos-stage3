#!/usr/bin/env python3
"""Validate the declarative Migration & Reverse Engineering Engine contract."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "integrations/migration-reverse-engineering-engine.json"

def validate(data):
    assert data["id"] == "migration-reverse-engineering-engine"
    assert [s["id"] for s in data["sources"]] == ["chromium-browser", "chromiumos"]
    assert data["sources"][0]["canonical_url"] == "https://chromium.googlesource.com/chromium/src"
    assert data["sources"][1]["canonical_url"] == "https://chromium.googlesource.com/chromiumos/manifest"
    assert [p["stage"] for p in data["pipeline"]] == list(range(1, 7))
    assert len({p["id"] for p in data["pipeline"]}) == 6
    assert {p["id"] for p in data["pipeline"]} == {
        "source-acquisition", "static-analysis", "semantic-classification",
        "adapter-design", "profile-assembly", "qualification"
    }
    assert set(data["profiles"]) == {"frontend", "backend", "headless"}
    assert data["policy"]["source_execution_during_analysis"] is False
    assert data["policy"]["automatic_rewrite"] is False
    assert data["policy"]["automatic_build"] is False
    assert data["policy"]["automatic_install"] is False
    assert data["policy"]["automatic_device_mutation"] is False
    assert data["policy"]["automatic_firmware_or_vboot_signing"] is False
    assert "Ash/Chrome" in data["profiles"]["frontend"]["not_a_replacement_for"]
    assert "GN/Ninja" in data["profiles"]["backend"]["not_a_replacement_for"]
    assert "loopback-only-CDP" in data["profiles"]["headless"]["requirements"]
    assert set(data["consumers"]) == {
        "chromium-browser-git-source-to-qt", "chromiumos-git-source-to-qt",
        "chromium-browser-git-source-to-kde", "chromiumos-git-source-to-kde",
        "headless-chromium-automation"
    }
    assert len(data["promotion_requirements"]) >= 5
    assert len(data["explicit_exclusions"]) >= 5

if __name__ == "__main__":
    data = json.loads(PATH.read_text(encoding="utf-8"))
    validate(data)
    print("Migration & Reverse Engineering Engine contract: valid")
