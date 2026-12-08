#!/usr/bin/env python3
"""Offline validation for KDE Neon reference and ChromiumOS channel source matrix."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

reference = load("integrations/neon-reference.json")
assert reference["schema_version"] == 1
assert reference["defaults"]["edition"] == "neon-developer-stable"
assert len(reference["upstream"]["pinned_commit"]) == 40

matrix = load("integrations/chromiumos-neon-channel-matrix.json")
assert matrix["schema_version"] == 1
expected = {
    "stable": "user",
    "dev": "developer",
    "beta": "testing",
    "canary": "unstable",
}
actual = {item["chromiumos_channel"]: item["neon_edition"] for item in matrix["channel_matrix"]}
assert actual == expected, (actual, expected)
assert matrix["release_semantics"]["same_artifact_promotion_only"] is True
assert matrix["release_semantics"]["rebuild_on_channel_promotion"] is False
assert matrix["source_contract"]["resolve_every_input_to_immutable_revision"] is True
for key, value in matrix["safety"].items():
    assert value is True, f"Safety policy must remain true: {key}"
print("KDE Neon reference contract: valid")
print("ChromiumOS-stage3 channel source matrix: valid")
for channel, edition in expected.items():
    print(f"{channel}: KDE Neon {edition}")
