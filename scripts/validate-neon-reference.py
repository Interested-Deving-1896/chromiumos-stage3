#!/usr/bin/env python3
"""Offline validation for the pinned KDE Neon host-reference contract."""
import json
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "integrations/neon-reference.json"
data = json.loads(path.read_text(encoding="utf-8"))
assert data["schema_version"] == 1
assert data["defaults"]["edition"] == "neon-developer-stable"
assert data["upstream"]["commit"] and len(data["upstream"]["commit"]) == 40
assert data["test_matrix"]["primary"] == "neon-developer-stable"
assert set(data["test_matrix"]["regression"]) == {"neon-testing", "neon-user"}
assert data["test_matrix"]["forward_compatibility"] == ["neon-developer-unstable"]
for key, value in data["safety"].items():
    assert value is True, f"Safety policy must remain true: {key}"
print("ChromiumOS-stage3 KDE Neon reference contract: valid")
print("Pinned Neon commit:", data["upstream"]["commit"])
