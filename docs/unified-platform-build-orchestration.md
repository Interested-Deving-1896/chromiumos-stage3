# Unified platform build orchestration: BDFS, KPort, KDE Neon and Linux distributions

## Objective

Yes: these systems are intended to interact as one coordinated build and distribution architecture. The integration is an orchestration layer with specialist adapters, not a replacement package manager or a single generic Linux build system.

- **ChromiumOS-stage3** supplies the ChromiumOS target profile and adapters to ChromiumOS-native build, board, kernel, image and release mechanisms.
- **BDFS** owns the Blended Unified Namespace, immutable source/artifact identity, quarantine, qualification, provenance, content-addressed artifact lifecycle and rootfs artifact metadata.
- **KPort** contributes package catalog, dependency/feature and CPU/GPU/TPU/NPU compatibility metadata. It is a package-target and hardware-capability adapter, not ChromiumOS's package manager.
- **kde-neon-editions** owns the KDE Neon edition/source lineage, Qt/KDE source locks, packaging/patch metadata and developer/test reference workflows.
- **Linux Distros/Distributions Build Pipeline** is the planned cross-distribution orchestration monorepo. It should coordinate distribution-specific adapters and shared build plans; it must not erase each distribution's package manager, boot, kernel or release semantics.

The machine-readable contract is integrations/unified-platform-build-orchestration.json. The normalized build-plan contract is schemas/platform-build-plan.schema.json.

## How the components interact

The future Linux Distros Build Pipeline acts as a control plane and creates versioned build plans. ChromiumOS-stage3, KDE Neon and other distribution adapters resolve native sources and dependencies, then submit isolated build jobs to ephemeral target-specific workers. BDFS is the shared artifact/provenance plane. KPort contributes package-target and hardware-compatibility metadata. Qualified artifacts return to the appropriate native release adapter.

The control plane creates and validates plans; it does not run privileged build commands on the coordinator. Build workers are ephemeral, unprivileged and isolated per distribution/board/architecture. BDFS is the shared artifact and provenance plane. KPort's package metadata and KDE Neon source metadata are inputs to target adapters, not authority to overwrite native distribution policy.

## Mapping the ChromiumOS components

| Area | Owning authority | Role of the integrated engines |
|---|---|---|
| Portage/eBuild dependency graph | ChromiumOS native build | Resolve and validate ebuild dependencies in the board context; normalize metadata for cross-distro planning. KPort does not replace Portage. |
| Board configurations | ChromiumOS board overlays/profiles | Select, pin, validate and pass board profiles to the native builder. |
| Sysroots/toolchains | ChromiumOS board-matched toolchain flow | Provision disposable pinned sysroots; record toolchain identity and ABI constraints. |
| Qt/KDE stack | Neon source lineage + ChromiumOS target adapter | Resolve Neon edition source locks, then compile against the selected ChromiumOS sysroot/toolchain using ChromiumOS-compatible recipes. |
| Kernel | ChromiumOS kernel/build authority plus selected kernel provider | Select a candidate through a provider interface; validate config, ABI, modules, firmware and board support before use. |
| Image assembly | ChromiumOS native image tooling | Orchestrate and validate native rootfs, partition, slot and image outputs; BDFS stores qualified outputs and provenance. |
| Verified boot | ChromiumOS native vboot policy/tooling | Validate metadata and signatures; signing keys and signing execution remain in a separate protected boundary. |
| Release/update/recovery | ChromiumOS native release tooling | Coordinate test, metadata, recovery, rollback and promotion gates; promote the exact qualified artifact without rebuilding. |

## Important package-manager boundary

The future pipeline may expose a normalized dependency model, but it must preserve each target's native package semantics:

- ChromiumOS: Portage/eBuild and board-specific package configuration.
- KDE Neon: Debian/Ubuntu package metadata and Neon packaging/patches for its own environment and source lineage.
- KPort: Pacstall-oriented package catalog and KPort-specific package semantics.
- Other Linux distributions: their own package manager, repository snapshot, dependency solver and signing model.

A normalized graph is an exchange format, not a universal solver that silently rewrites one distribution's package graph into another's. Cross-distribution packages must be rebuilt for the destination target and validated there; binaries are not copied across incompatible roots.

## BDFS and KPort relationship

BDFS is the shared artifact trust boundary. Source snapshots and build outputs enter quarantine with immutable identities. BDFS independently verifies provenance, digest, license and policy before qualification. The ChromiumOS adapter then checks board, architecture, release, ABI and boot compatibility before accepting an artifact.

KPort can publish static package/dependency/feature/hardware metadata for review and consume verified artifacts for supported downstream targets. Pacscripts are parsed as data and never sourced or executed by discovery. KPort cannot write BDFS objects, promote artifacts or mutate ChromiumOS Portage state.

## KDE Neon relationship

The already-defined Stage3 channel source mapping remains:

- Stable → Neon User
- Dev → Neon Developer
- Beta → Neon Testing
- Canary → Neon Unstable

Neon is the KDE/Qt source lineage selector, not the ChromiumOS root filesystem. The selected KDE/Qt source revisions and packaging inputs are pinned, then compiled in the ChromiumOS board/sysroot using target-compatible recipes. Neon Developer's relationship to Unstable plus development libraries is retained in the source contract.

## Build lifecycle

1. Resolve immutable sources, package snapshots, patchsets and toolchain inputs.
2. Select distribution, board, architecture, release and feature profile.
3. Resolve the target-native package graph and validate dependency closure.
4. Provision a disposable, pinned, board-matched sysroot and toolchain.
5. Build Qt/KDE and other selected components using target-native recipes.
6. Build platform services and kernel through the target's native adapters.
7. Assemble rootfs, slots and images using the target's native image tooling.
8. Generate SBOM, provenance, checksums and reproducibility evidence.
9. Submit outputs to BDFS quarantine and obtain independent qualification.
10. Run board, graphics, boot, verified-boot, update, recovery, rollback and regression qualification.
11. Promote the exact qualified artifact through native release tooling; do not rebuild during promotion.

## Security and execution boundaries

The current Stage3 build is not yet a safe executable end-to-end implementation. Its legacy build script remains disabled. This contract does not enable Portage execution, sysroot creation, kernel builds, image assembly, device access, firmware flashing, verified-boot signing, enrollment or production release.

The next implementation steps are to align schemas across the projects, build read-only resolvers and dependency-graph adapters, then add isolated unprivileged component builds. Board/image and boot qualification follow only after the component pipeline is reproducible. Signing and production release remain a separate authorization gate.

## Status

This commit adds the orchestration architecture, machine-readable role/authority contract, build-plan schema and offline validation. It does not claim that the future Linux Distros Build Pipeline monorepo already exists or that live cross-repository APIs, package builds, kernel builds or ChromiumOS images are operational.
