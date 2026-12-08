#!/usr/bin/env python3
"""Validate Stage3's BDFS Blended Unified Namespace and bidirectional contracts."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "integrations" / "bdfs.json"
SCHEMAS = (
    ROOT / "schemas/bdfs/source-snapshot.schema.json",
    ROOT / "schemas/bdfs/artifact-manifest.schema.json",
    ROOT / "schemas/bdfs/dm-verity-binding.schema.json",
)

def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)

try:
    data = json.loads(CONTRACT.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    fail(f"cannot read BDFS contract: {exc}")

engine = data.get("engine", {})
namespace = engine.get("target_namespace", {})
if data.get("schema_version") != 1 or data.get("project") != "chromiumos-stage3":
    fail("unexpected BDFS contract schema or project")
if engine.get("id") != "chromiumos-stage3-bdfs-engine":
    fail("unexpected Stage3 BDFS engine identity")
if namespace.get("id") != "bdfs-blended-unified-namespace" or namespace.get("name") != "BDFS Blended Unified Namespace":
    fail("Stage3 BDFS engine must target the BDFS Blended Unified Namespace")
if namespace.get("authority") != "BDFS" or namespace.get("mount_or_write_enabled") is not False:
    fail("BDFS must own namespace authority and live writes must remain disabled")
if namespace.get("namespace_policy") != "publish-only-through-versioned-BDFS-adapter-contract":
    fail("Stage3 must publish through the BDFS adapter, not create a parallel namespace")
upstream = engine.get("upstream_implementation", {})
if upstream.get("repository") != "https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework":
    fail("BDFS upstream implementation identity is missing")
if not re.fullmatch(r"[0-9a-f]{40}", upstream.get("revision", "")):
    fail("BDFS implementation must be pinned to a full commit SHA")
if upstream.get("kernel_filesystem_type") != "bdfs_blend":
    fail("BDFS kernel blended filesystem type must be recorded")
if upstream.get("mount_owner") != "BDFS":
    fail("BDFS must own blend mount lifecycle")
probe = engine.get("read_only_integration", {})
if probe.get("operation") != "bdfs status --json plus read-only /proc/self/mountinfo inspection":
    fail("read-only BDFS namespace probe contract is missing")
if "bdfs blend mount" not in probe.get("mutating_commands_never_invoked", []):
    fail("Stage3 must not invoke BDFS mount mutation commands")
publisher = probe.get("publisher_policy", {})
for key in ("explicit_confirmation_required", "overwrite_existing", "create_exchange_directories",
            "artifact_binary_transfer", "trust_promotion"):
    expected = key in ("explicit_confirmation_required",)
    if publisher.get(key) is not expected:
        fail(f"unsafe BDFS publisher policy: {key}")
if publisher.get("write_scope") != "single-new-JSON-record-only":
    fail("BDFS publisher must be restricted to one new JSON record")
exchange = engine.get("bidirectional_exchange", {})
if exchange.get("protocol_version") != "1.0":
    fail("unsupported BDFS exchange protocol")
for key in ("stage3_to_bdfs", "bdfs_to_stage3", "kport_exchange"):
    if not exchange.get(key):
        fail(f"missing bidirectional exchange leg: {key}")
if exchange["stage3_to_bdfs"].get("direction") != "ChromiumOS-stage3 -> BDFS":
    fail("invalid Stage3-to-BDFS direction")
if exchange["bdfs_to_stage3"].get("direction") != "BDFS -> ChromiumOS-stage3":
    fail("invalid BDFS-to-Stage3 direction")
if exchange["kport_exchange"].get("bdfs_revalidates_all_kport_returns") is not True:
    fail("BDFS must revalidate KPort-returned metadata")
for key, direction in (("bdfs_to_kport", "BDFS -> KPort"), ("kport_to_bdfs", "KPort -> BDFS")):
    if exchange.get(key, {}).get("direction") != direction:
        fail(f"missing explicit bidirectional KPort leg: {key}")
if engine.get("trust_lifecycle", {}).get("fail_closed") is not True:
    fail("trust lifecycle must fail closed")
if engine.get("namespace_layout", {}).get("no_private_mountpoint_or_parallel_stage3_namespace") is not True:
    fail("parallel Stage3 namespace is forbidden")
if engine.get("native_authority", {}).get("chromiumos") is None:
    fail("ChromiumOS native authority boundary is missing")
policy = data.get("policy", {})
for key in ("automatic_source_execution", "automatic_source_ingestion", "automatic_build",
            "automatic_artifact_promotion", "automatic_install", "automatic_mount_or_btrfs_mutation",
            "automatic_rootfs_or_dm_verity_generation", "automatic_device_mutation",
            "automatic_vboot_or_firmware_signing", "production_signing_key_access",
            "kport_package_execution"):
    if policy.get(key) is not False:
        fail(f"{key} must remain false")
for schema in SCHEMAS:
    try:
        schema_data = json.loads(schema.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read {schema.relative_to(ROOT)}: {exc}")
    if schema_data.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(f"{schema.name} must use JSON Schema 2020-12")
    if schema_data.get("type") != "object" or not schema_data.get("required"):
        fail(f"{schema.name} must define a required object contract")

print("Validated BDFS Blended Unified Namespace target, bidirectional BDFS/KPort contracts, safety gates, and 3 schemas.")
