#!/usr/bin/env python3
"""Offline invariants for the unified platform build orchestration contract."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

contract = load("integrations/unified-platform-build-orchestration.json")
assert contract["schema_version"] == 1
assert contract["status"] == "architecture-contract-and-offline-validation"
participants = contract["participants"]
assert set(participants) == {
    "chromiumos_stage3", "bdfs", "kport", "kde_neon_editions",
    "linux_distros_build_pipeline",
}
assert participants["linux_distros_build_pipeline"]["status"] == "planned-not-yet-integrated"
assert participants["linux_distros_build_pipeline"]["repository"] is None
assert "native-portage-ebuild-build-graph-adaptation" in participants["chromiumos_stage3"]["authority"]
assert "content-addressed-storage" in participants["bdfs"]["authority"]
assert "cpu-gpu-tpu-npu-compatibility-descriptors" in participants["kport"]["authority"]
assert "neon-edition-source-locks" in participants["kde_neon_editions"]["authority"]

native = contract["orchestration"]["chromiumos_native_adapters"]
for key in ("package_graph", "board_configuration", "image_assembly", "verified_boot", "release"):
    assert ("remains authoritative" in native[key] or "remain authoritative" in native[key]), key
assert contract["orchestration"]["promotion"]["same_artifact_only"] is True
assert contract["orchestration"]["promotion"]["rebuild_on_promotion"] is False

expected = {"stable": "user", "dev": "developer", "beta": "testing", "canary": "unstable"}
assert contract["orchestration"]["neon_channel_source_mapping"] == expected
for key, value in contract["security"].items():
    assert value is True, f"Security policy must remain true: {key}"

schema = load("schemas/platform-build-plan.schema.json")
assert schema["properties"]["schema_version"]["const"] == 1
assert schema["properties"]["artifact_policy"]["properties"]["destination"]["const"] == "bdfs-blended-unified-namespace"
assert schema["properties"]["artifact_policy"]["properties"]["promotion_rebuild"]["const"] is False
print("Unified platform build orchestration contract: valid")
print("ChromiumOS native build authority boundaries: valid")
print("BDFS artifact lifecycle and KPort metadata boundaries: valid")
print("KDE Neon channel source mapping: valid")
print("Future Linux Distros Build Pipeline is explicitly marked planned, not live")
