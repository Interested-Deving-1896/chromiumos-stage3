# BDFS integration for ChromiumOS-stage3

## Purpose and namespace target

The Stage3 BDFS engine targets the **BDFS Blended Unified Namespace**. It does not create a ChromiumOS-specific parallel namespace, private object store or independently managed mountpoint. BDFS owns namespace layout, object identity, source qualification, content-addressed integrity, provenance and filesystem/root-tree lifecycle. Stage3 publishes typed descriptors through a versioned BDFS adapter.

The upstream implementation is [BDFS](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework), pinned in the Stage3 contract at `7e38f8ab69b4bf7f010f5d03a8be1f260a7b3fd2`. Its blended namespace presents a BTRFS writable upper and DwarFS compressed lower through the `bdfs_blend` kernel filesystem or a userspace `fuse-overlayfs` backend. BDFS owns mount lifecycle; Stage3 uses an already-mounted namespace and does not invoke mount/unmount or promote/demote commands.\n\nThe machine-readable contract is [`integrations/bdfs.json`](../integrations/bdfs.json); the source, artifact and dm-verity record formats are defined under [`schemas/bdfs/`](../schemas/bdfs/).

## Bidirectional BDFS exchange

- **ChromiumOS-stage3 → BDFS:** submit immutable source snapshot descriptors, build-intent metadata and reviewed artifact/rootfs candidates. Submission is not trust promotion. BDFS independently checks provenance, digest, licensing and policy before any object can leave quarantine.
- **BDFS → ChromiumOS-stage3:** return qualification decisions, content-addressed artifact identities and provenance references. Stage3 validates the returned schema, namespace identity, digest, board, release and architecture compatibility before consuming an artifact.
- **KPort → BDFS/Stage3:** return package/dependency, USE-flag, hardware compatibility and target requirements as untrusted metadata. BDFS revalidates these records; KPort cannot write namespace objects, promote artifacts or alter source provenance.
- **BDFS ↔ KPort:** artifact handoff remains through BDFS-owned verified descriptors. KPort remains a downstream package-target consumer; it does not become a ChromiumOS image builder or replace Portage/eBuild.

The exchange is bidirectional at the contract level. It is not permission for either peer to overwrite the other's authoritative state. Each direction has a protocol version, typed records, acceptance rules and explicit authority.

## Data and trust model

1. Source snapshots require canonical origin, immutable commit, source-tree SHA-256, acquisition provenance and license status.
2. Artifacts require content digest, format, architecture, board, release, source revision/tree digest, producer and SBOM identity.
3. Rootfs/dm-verity records bind algorithm, salt, block sizes, data size, root hash, verity-tree digest, kernel command-line binding, slot, board, release and source revision.
4. Trust moves only from `quarantined` to `verified` after provenance/digest/license/policy checks, then to `eligible` after target compatibility checks. Missing or conflicting evidence fails closed.
5. A digest alone does not prove reproducibility, publisher authenticity or compatibility. Those are separate qualification results.

## Responsibility boundaries

| System | Authority |
|---|---|
| ChromiumOS-stage3 | ChromiumOS source/build/board integration and native release metadata |
| BDFS | BDFS Blended Unified Namespace, source qualification, content-addressed integrity, provenance, filesystem/root-tree lifecycle |
| KPort | Downstream package catalog, Pacstall target semantics, USE-flag and hardware-compatibility metadata |

ChromiumOS retains `repo`, GN/Ninja, Portage/eBuild, boards, kernel, firmware, verified boot, recovery and A/B update/rollback authority. Btrfs mutable state must never become a boot or recovery dependency.

## Implementation status and gates

Implemented in this Stage3 change: declarative engine contract, three JSON Schemas, deterministic contract validator, fixture-based tests, and CI wiring. This is not yet a live BDFS connector or a completed artifact pipeline. No BDFS repository API has been invoked, no content has been ingested into the real blended namespace, and no KPort package data has been exchanged.

Live adapter implementation requires the actual BDFS Blended Unified Namespace API/schema and authenticated least-privilege endpoint details. Until those are available and reviewed, source execution, ingestion, builds, artifact promotion, installation, mounts, Btrfs mutation, rootfs/dm-verity generation, device writes and vboot/firmware signing remain disabled.


## Read-only runtime discovery

[`scripts/bdfs-namespace-probe.py`](../scripts/bdfs-namespace-probe.py) calls the documented `bdfs status --json` read-only status interface and can verify a supplied, already-mounted blend mountpoint against `/proc/self/mountinfo`. It recognizes the BDFS kernel filesystem type `bdfs_blend` and a userspace FUSE overlay candidate. It never mounts, unmounts, writes, promotes, demotes, imports or exports data. Fixture tests use a fake CLI and synthetic mount table; CI does not inspect or modify a host BDFS mount.

## Explicit BDFS/KPort directions

- **BDFS → KPort:** BDFS provides verified artifact descriptors and provenance for supported downstream targets.
- **KPort → BDFS:** KPort returns static package metadata (dependencies, USE flags, CPU/GPU/NPU requirements and target constraints). Pacscripts are parsed as data and never sourced or executed. BDFS validates these records before any acceptance.


## Guarded file-based exchange adapter

[`scripts/bdfs-namespace-publish.py`](../scripts/bdfs-namespace-publish.py) provides an explicit metadata-only publishing path after the read-only probe confirms an existing BDFS blend mount. It requires `--confirm-write`, accepts only typed JSON records for the selected direction, refuses symlinked or missing exchange directories, creates new files exclusively (never overwrites), and writes no binaries or filesystem images.

| Direction | Existing directory under the BDFS mount | Trust gate |
|---|---|---|
| Stage3 → BDFS | `exchange/stage3/inbound` | `quarantined` source/artifact/rootfs candidates |
| BDFS → Stage3 | `exchange/stage3/outbound` | qualification/provenance responses |
| BDFS → KPort | `exchange/kport/outbound` | verified/eligible artifact descriptors only |
| KPort → BDFS | `exchange/kport/inbound` | quarantined package metadata only |

The destination directories must be provisioned by the BDFS administrator; the adapter will not create them. A publish command writes only one JSON record and does not promote trust. BDFS remains responsible for validating inbound metadata and changing trust state. CI exercises all four safety boundaries with temporary fixture directories and a fake BDFS CLI; it does not write to a real BDFS mount.


## KPort-side adapter implementation

A separate draft PR, [KPort #101](https://github.com/Interested-Deving-1896/KPort/pull/101), now contains the KPort-side filesystem exchange adapter. The Stage3 KPort contract pins its current adapter branch head at `d3da150997ece6ee122531b1396b9a23a058909c` and records the PR as draft pending CI and review.

The adapter implements both peer directions:

- **KPort → BDFS:** statically extracts only literal metadata from human-reviewed pacscripts, includes each package-file SHA-256 and immutable KPort source revision, and writes records only as `quarantined` into the pre-provisioned `exchange/kport/inbound` directory. Pacscripts are never sourced or executed.
- **BDFS → KPort:** reads descriptors from `exchange/kport/outbound` and accepts only descriptors marked `eligible` with `license_status=reviewed`. It does not download or install artifacts.

The adapter requires explicit write confirmation and pre-existing, non-symlink exchange directories. It does not mount BDFS, create namespace directories, promote trust, build packages or modify devices. Its tests use temporary fixtures. The dedicated KPort workflow is newly added on the PR branch; because GitHub only activates a newly introduced workflow after it is present on the default branch, its own first run is not yet available. This remains a draft, review-gated peer implementation, not a live BDFS/KPort exchange.
