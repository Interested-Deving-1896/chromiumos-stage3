# KDE Neon ↔ ChromiumOS-stage3 release source matrix

## Required channel mapping

ChromiumOS-stage3 adopts the requested four-lane source mapping:

| ChromiumOS-stage3 channel | KDE Neon edition | Intended source maturity |
|---|---|---|
| Stable | User Edition | Released KDE software after Neon QA |
| Dev | Developer Edition | Unstable edition plus development libraries |
| Beta | Testing Edition | Pre-release bugfix branches with Neon QA |
| Canary | Unstable Edition | New-feature branches without Neon QA |

The machine-readable source of truth is [`integrations/chromiumos-neon-channel-matrix.json`](../integrations/chromiumos-neon-channel-matrix.json).

## What “build ChromiumOS from KDE Neon sources” means

The Neon edition is the authoritative **KDE/Qt source and package-lineage selector** for that channel. Stage3 should fetch the corresponding KDE/Qt source revisions, Neon packaging metadata and approved dependency sources, then adapt and compile them inside the ChromiumOS board/sysroot and build graph.

This does **not** mean using a Neon ISO as the ChromiumOS root filesystem, copying Neon binaries directly into a ChromiumOS image, or replacing ChromiumOS's canonical source manifest, board overlays, toolchains, Portage/eBuild, Chrome/Ash, kernel, firmware, image, verified-boot, recovery or update systems. Those remain ChromiumOS-owned.

Each release input must be locked to immutable Git commits, source tarballs and/or package-repository snapshots. Record patchsets, dependency closure, checksums/signatures, toolchain digest and build recipe. Moving Neon repositories or package indexes must never be consumed directly by a release build.

## Important release-model distinction

Upstream ChromeOS documents a release process in which an image is built and published to Canary, then promoted through Dev, Beta and Stable; channel identity is not a separate compile-time build mode. ChromiumOS-stage3's requested Neon mapping is therefore an explicit **custom, channel-specific source-build-train extension**, not a description of Google's internal build process.

To avoid unsafe or irreproducible promotions:
- A promotion must move the exact same tested artifact, without rebuilding it.
- Cross-lane promotion is allowed only when the source lock and complete build provenance are identical.
- If the Neon source edition changes, that is a distinct build train and must pass its own gates; it is not silently promoted as if it were the same artifact.
- Channel labels must not create channel-specific runtime behavior by themselves.

## Edition semantics matter

KDE's current download page describes User as released KDE software, Testing as pre-release software from bugfix branches with QA, Unstable as new-feature branches without QA, and Developer as the Unstable edition with development libraries preinstalled. Consequently, Developer is not a separate “stable developer” source branch. The requested mapping is preserved exactly, with that distinction captured in the matrix.

## Implementation sequence

1. Resolve each edition to signed/verified immutable source and package snapshots.
2. Build Qt, KDE Frameworks, Plasma and selected KDE applications through ChromiumOS-compatible recipes in each board/sysroot.
3. Generate dependency, ABI and license reports; reject unsupported host-only or Ubuntu-specific assumptions.
4. Publish qualified outputs through the BDFS Blended Unified Namespace with provenance and integrity metadata.
5. Let KPort consume qualified catalog/compatibility metadata; it does not replace Portage or perform unverified installation.
6. Run per-lane unit, integration, board, graphics, session, browser and upgrade/regression tests.
7. Keep image assembly, signing, firmware, device flashing and production release disabled until separately reviewed and authorized.

## Current execution boundary

This change defines and validates the architecture and channel contract only. It does not yet fetch Neon source snapshots, cross-compile Qt/KDE, create ChromiumOS images, or enable privileged runners, signing, installation or device operations.
