#!/usr/bin/env python3
"""Fail-closed validation for FSA Chromium/ChromiumOS source policy."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "integrations/fsa-chromium-source-management.json").read_text())
SCHEMA = json.loads((ROOT / "schemas/fsa-chromium-source-management.schema.json").read_text())

assert SCHEMA["$schema"].endswith("2020-12/schema")
assert DATA["schema_version"] == 1
assert set(DATA["targets"]) == {"chromium_browser", "chromiumos"}
inventory = DATA["live_inventory"]
assert inventory["complete"] is True and inventory["total_projects"] == 380
assert inventory["pages"] == 4 and inventory["include_subgroups"] is True
for name, target in DATA["targets"].items():
    assert target["discovery_enabled"] is True, name
    assert target["reclone_mode"] == "disabled", name
    ids, paths = set(), set()
    for project in target["candidate_projects"]:
        assert isinstance(project["id"], int) and project["id"] > 0
        assert project["id"] not in ids, f"{name}: duplicate project ID"
        assert project["path"] not in paths, f"{name}: duplicate project path"
        assert project["source_authority_verified"] is False, f"{name}: unverified source marked authoritative"
        assert project["reclone_eligible"] is False, f"{name}: unverified source marked reclone eligible"
        ids.add(project["id"])
        paths.add(project["path"])
provider = DATA["providers"]["inventory"]
reclone = DATA["providers"]["shallow_reclone"]
assert provider["mode"] == "read_only"
assert reclone["mode"] == "plan_only" and reclone["enabled"] is False
for key in ("automatic_force_push", "automatic_history_rewrite",
            "automatic_source_promotion", "stage3_ci_has_gitlab_credentials"):
    assert DATA["policy"][key] is False, key
for key in ("inventory_read_only", "partial_inventory_marked_incomplete",
            "verify_project_id_and_path", "canonical_sources_never_rewritten",
            "per_project_rewrite_approval"):
    assert DATA["policy"][key] is True, key
print("FSA Chromium source-management contract: valid")
print("Chromium Browser + ChromiumOS profiles; inventory read-only; reclone disabled")
