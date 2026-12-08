# KDE Neon as ChromiumOS-stage3's default development reference

## Decision

Use [Interested-Deving-1896/kde-neon-editions](https://github.com/Interested-Deving-1896/kde-neon-editions) as the default host-side KDE Neon reference for planning, templating, developer tooling and testing of ChromiumOS-stage3's Qt 6/KDE 6 integration.

The default edition is **KDE Neon Developer Edition Stable**. Neon Testing and User provide regression lanes; Developer Unstable provides forward-compatibility coverage.

The machine-readable pin and policy are in [integrations/neon-reference.json](../integrations/neon-reference.json).

## Why target the Neon project itself

The Neon repository already defines the edition split, upstream KDE Neon tracks, shared CI templates and ISO build orchestration. Treating that repository as the integration target gives Stage3 one real, maintainable host baseline and a place to develop reusable Qt/KDE templates. It avoids inventing a second KDE distribution abstraction inside Stage3.

Stage3 consumes Neon as a host development environment and template provider. It does not absorb or fork Neon into the ChromiumOS image.

## Responsibilities

| Component | Responsibility |
|---|---|
| KDE Neon Developer Stable | Default host OS, Qt/KF6/Plasma development, UI prototypes, host tools and primary unprivileged CI baseline |
| KDE Neon Testing/User | Regression, desktop compatibility and upgrade tests |
| KDE Neon Developer Unstable | Forward compatibility with upcoming Qt/KDE changes |
| ChromiumOS-stage3 | ChromiumOS manifest, board, sysroot, GN/Ninja, Portage/eBuild, image, boot, recovery and release workflows |
| BDFS | BDFS Blended Unified Namespace, content identity, provenance and artifact qualification |
| KPort | Package catalog and downstream compatibility metadata; not a replacement for Portage |

Neon packages, libraries and rootfs assumptions must not be copied directly into ChromiumOS. Cross-target packaging must use the relevant ChromiumOS board/sysroot and platform-native dependency model.

## Workflow

1. Design and prototype host-side Qt/KDE applications on Neon Developer Stable.
2. Keep reusable Qt/KDE app, service, packaging and CI templates in kde-neon-editions.
3. Run offline contract validation and unprivileged host tests on Developer Stable.
4. Run regression checks on Neon Testing and User; run forward-compatibility checks on Developer Unstable.
5. Keep Chromium and ChromiumOS source checkout/build workflows native to their canonical repositories and Stage3's pinned board/toolchain contracts.
6. Require exact Qt WebEngine ↔ Chromium source/patchset compatibility.
7. Exchange typed, versioned, provenance-bearing metadata with BDFS and KPort. BDFS independently qualifies artifact bytes before Stage3 can consume them.

## Safety boundaries

This integration does not enable Neon ISO publishing, scheduled image builds, privileged runners, automatic installation, host mutation, ChromiumOS image installation, device flashing, firmware changes, enrollment or vboot signing. It does not expose production secrets or signing keys to Neon CI.

ChromiumOS retains authority over Ash, Chrome, verified boot, firmware, recovery, A/B updates and board-specific release semantics. KDE Plasma is the developer/desktop integration target, not an implicit replacement for the ChromiumOS system UI.

## Implementation status

The Neon repository now contains a draft reference manifest, implementation plan and offline validator with a dedicated unprivileged GitHub Actions workflow. Stage3 pins this integration contract. The next qualification step is to validate both repositories' CI, then add a read-only metadata consumer and host-side fixture tests. No live cross-build, artifact download, installation or device operation is claimed.
