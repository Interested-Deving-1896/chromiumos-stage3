# Complete ChromiumOS source ingestion and Qt/QML/KDE downstream architecture

## Objective

ChromiumOS-stage3 is intended to become a comprehensive downstream product built from the complete canonical ChromiumOS source graph, with Qt 6, QML and KDE Plasma 6 as its default desktop/application architecture. This is a source-analysis, adaptation and staged migration program—not a mechanical translation of every source file into Qt.

## 1. Import the complete upstream source graph

ChromiumOS is a multi-repository checkout. The canonical entry point is the public ChromiumOS `repo` manifest:

- Manifest: https://chromium.googlesource.com/chromiumos/manifest
- Git host: https://chromium.googlesource.com/
- Chromium browser source: https://chromium.googlesource.com/chromium/src

A complete source import means resolving the selected manifest revision and every project, path, remote, revision, include and local-manifest contribution it references. Chromium Browser is a separate source graph and must additionally resolve its `DEPS` dependencies through depot_tools/gclient. The Chromium and ChromiumOS source locks are related but must not be conflated.

**Do not copy the entire upstream source checkout into Stage3's Git history.** The source graph is very large and independently versioned. Stage3 Git should hold the downstream manifest/overlays, patches, adapters, source-lock metadata, schemas and build definitions. Full source snapshots and verified mirrors belong in BDFS's content-addressed source store, with exact immutable commit identities and provenance. A generated lock records every project so that the complete checkout can be reconstructed.

The existing source fetcher is an initial acquisition utility, not yet proof of a complete audited import. It must be extended to emit the full project-level lock, include/local-manifest closure, per-project object identities and license inventory before a snapshot can be accepted as complete.

## 2. Default Stage3 user experience

| Layer | Stage3 default |
|---|---|
| Desktop session | KDE Plasma 6 |
| UI/application framework | Qt 6 |
| Declarative interface | QML |
| KDE application framework | KDE Frameworks 6 |
| Adaptive application UI | Kirigami where appropriate |
| Developer environment | KDE Neon Developer Edition |
| Embedded browser engine | Qt WebEngine with its exact compatible Chromium snapshot and patchset |

KDE Plasma is the intended default interactive session for the Stage3 downstream. Ash should remain available as a separately selectable compatibility session during migration; it must not be removed until the replacement passes feature, accessibility, graphics, input, power-management, suspend/resume, multi-user, kiosk and board qualification.

This is an intentional Stage3 downstream product decision. It is not a claim that upstream Google ChromeOS uses KDE Plasma.

## 3. What gets adapted—and what does not

The complete source graph is inventoried and classified. Each component is assigned to an adaptation profile:

### Qt/QML/KDE frontend

Use native Qt 6, QML, KDE Frameworks 6 and Plasma integration for the desktop shell, settings/control panels, launcher/workspace experience, supported applications, developer tools, accessibility and user-facing workflows.

### Backend service integration

For eligible user-space services, expose versioned APIs and adapt/refactor through Qt/C++, D-Bus or language-neutral service interfaces. QML consumes typed models and service APIs; it should not directly own privileged operations or platform internals. Existing services remain in place when a replacement would break ABI, security, lifecycle or board contracts.

### Native platform foundations

Do not rewrite the Linux kernel, drivers, firmware, bootloader, verified-boot implementation, cryptographic trust boundary, hardware initialization, Portage/eBuild, board sysroots or native image/update tools into Qt/QML. These are native platform foundations. Stage3 may build, configure, inspect and manage them through safe Qt/KDE control interfaces while retaining their required implementations and security boundaries.

### Chromium and browser runtime

Keep Chromium's GN/Ninja/DEPS build and browser security architecture. Qt WebEngine is the preferred embedded Qt browser engine and must use the Chromium snapshot and patchset matched to its Qt release. It is not a mechanical replacement for the Chromium browser or ChromeOS browser services.

## 4. Reverse-engineering and migration workflow

1. Resolve immutable ChromiumOS manifest and Chromium DEPS source graphs.
2. Record all projects, commits, remotes, paths, object identities, source digests, licenses and notices.
3. Inventory languages, build systems, APIs, service boundaries, board dependencies and security privilege.
4. Classify each project/component into Qt/QML/KDE frontend, backend adapter, native platform or browser-runtime profile.
5. Identify reusable upstream KDE/Qt components and existing Stage3 integrations before writing replacements.
6. Produce a component-specific architecture and migration plan with upstream diffs, license obligations and compatibility requirements.
7. Implement small reviewable adapters or refactors; do not run blind mass source rewrites.
8. Compile through the target's native build system and board-matched sysroot.
9. Test session, graphics, input, audio, networking, power, accessibility, hardware, boot, update and recovery behavior.
10. Submit source snapshots and build outputs to BDFS for provenance, quarantine, qualification and artifact exchange.

## 5. Roles across the wider architecture

- **ChromiumOS-stage3:** downstream product, source locks, overlays, Qt/KDE adaptation, native board adapters and release qualification.
- **BDFS:** complete immutable source snapshots, content-addressed storage, quarantine, provenance, SBOM, artifact qualification and exchange.
- **KPort:** reviewed package catalog and hardware-compatibility metadata; it does not replace Portage/eBuild.
- **kde-neon-editions:** Qt/KDE source lineage, Developer host reference, packaging and Qt/KDE build recipes.
- **Linux Distros/Distributions Build Pipeline:** future cross-distribution build-plan orchestration; it is not yet a live dependency.

## 6. Security, licensing and release boundaries

Every imported project retains its canonical origin, immutable revision, license, notices and attribution. A Git mirror is a replica, not a new source authority. Unreviewed hooks and bootstrap scripts are never executed during discovery. Source import is read-only and separate from build execution.

This architecture does not enable the legacy Stage3 build, device mutation, firmware flashing, production verified-boot signing, key access, enrollment or production release. The default KDE session is a target policy, not permission to install it onto devices. Default-session promotion requires a board-specific reproducible build and complete functional qualification.

## Current implementation status

This increment defines the downstream target policy, source-lock schema and offline invariants. It does not claim that the complete ChromiumOS/Chromium source graphs have already been fetched, mirrored, audited, converted or compiled. The existing `repo`/depot_tools acquisition path must be extended and run in a suitable isolated source worker before a complete source import can be claimed.
