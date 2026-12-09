# chromiumos-stage3

[![Built with Ona](https://ona.com/build-with-ona.svg)](https://app.ona.com/#https://github.com/Interested-Deving-1896/chromiumos-stage3)

## Purpose
ChromiumOS-stage3 is a ChromiumOS-focused source, build-integration and release-contract project. ChromiumOS remains authoritative for its source manifest, board workflows, kernel, firmware, verified boot, recovery and update semantics. Experimental and adjacent integrations are isolated behind pinned contracts and validation gates.

## Architecture

- [Brave Core integration](docs/brave-chromium-core-integration.md) defines separate **Chromium-Core** (browser) and **ChromiumOS-Core** (OS) profiles, with upstream/fork inventory, schema, validator and CI. Brave Core remains an optional browser customization layer; fork ancestry and patch provenance are not yet qualified.

- [FSA Chromium source discovery and mirror refresh](docs/fsa-chromium-source-discovery-reclone.md) with [separate Chromium Browser/ChromiumOS source-management contract](integrations/fsa-chromium-source-management.json), schema, validator and tests. FSA inventory is read-only; shallow reclone/history rewrite remains disabled pending per-project provenance and explicit approval.

- [Chromium Technology Convergence](docs/chromium-technology-convergence.md) with [machine-readable Chromium/Node.js/Electron source, compatibility, FSA and BDFS contract](integrations/chromium-technology-convergence.json), [schema](schemas/chromium-technology-convergence.schema.json), validator and tests. Chromium, Node.js and Electron retain distinct source/build/release authorities; Electron consumes a matched Chromium/Node/V8 tuple, Qt/QML/KDE remains the Stage3 product UI, FSA orchestrates controlled source updates, and BDFS owns immutable artifact provenance and qualification.
- [Build status and safety gate](BUILDING.md): the legacy build remains disabled pending a secure, reproducible replacement.
- [Adjacent project integration plan](docs/project-integration.md) and [pinned inventory](integrations/chromiumos-projects.json).
- [Source and recovery acquisition policy](docs/source-and-recovery-acquisition.md), [source registry](integrations/source-acquisition.json), [source fetcher](scripts/acquire-current-sources.py), and quarantined recovery importer.
- [Complete ChromiumOS source ingestion and Qt/QML/KDE downstream architecture](docs/chromiumos-qt-qml-kde-downstream.md), [machine-readable downstream policy](integrations/chromiumos-qt-qml-kde-downstream.json), and [complete source snapshot schema](schemas/chromiumos-source-snapshot.schema.json): full immutable `repo` manifest and Chromium `DEPS` graph, with KDE Plasma 6 / Qt 6 / QML as the intended Stage3 defaults.
- [NodeOS and Aurora-NodeOS integration](docs/nodeos-aurora-nodeos-integration.md) with [pinned NodeOS/Aurora source, fork-comparison, userspace boundary and fail-closed policy](integrations/nodeos-aurora-nodeos.json) plus [schema](schemas/nodeos-aurora-nodeos.schema.json). NodeOS is an optional, isolated Node.js userspace research reference; Aurora is a historical Ash/Aura UI reference. Neither replaces ChromiumOS platform authority or the Qt/QML/KDE Union Stage3 default.
- [V8 JavaScript engine subsystem](docs/v8-subsystem.md) with [machine-readable source, adapter, repository-classification and safety contract](integrations/v8-subsystem.json): Chromium `DEPS` is the sole browser V8 revision authority; GN/Ninja/depot_tools remain the build authority; optional language bindings and research forks are isolated and quarantined until qualified.
- [WebAssembly subsystem](docs/webassembly-subsystem.md) with [machine-readable repository inventory, runtime/compiler policy and fail-closed security contract](integrations/webassembly-subsystem.json) and [schema](schemas/webassembly-subsystem.schema.json): Chromium-matched V8 remains the browser WebAssembly runtime; standalone WASI/OCI runtimes and compilers are separately pinned and sandbox-qualified.
- [Qt-first Chromium Web Platform and rendering architecture](docs/qt-first-chromium-web-platform.md) with [machine-readable policy and upstream/fork snapshot](integrations/qt-first-chromium-web-platform.json): Qt/QML/KDE Union owns Stage3 product UI; Blink/V8 and Skia/cc/Viz remain the web-platform and content-rendering authorities; Qt WebEngine is consumed only as a matched Qt/Chromium release.
- [Gentoo KDE packaging, NodeGui, Node.qml, node-3d/qml and Canonic integration](docs/gentoo-kde-nodegui-node-qml-canonic.md) with [machine-readable source roles and safety contract](integrations/gentoo-kde-nodegui-node-qml-canonic.json).
- [Chromium/ChromiumOS Git-source-to-Qt engines](docs/chromium-qt-source-engines.md) with [machine-readable contracts](integrations/qt-source-engines.json).
- [Chromium/ChromiumOS Git-source-to-KDE engines](docs/chromium-kde-source-engines.md) with [machine-readable contracts](integrations/kde-source-engines.json).
- [Headless Chromium automation and testing](docs/headless-chromium-automation.md) with [machine-readable contract](integrations/headless-chromium.json).
- [KDE Neon reference target](docs/kde-neon-reference-target.md), [host-reference contract](integrations/neon-reference.json), and [ChromiumOS channel-to-Neon source matrix](integrations/chromiumos-neon-channel-matrix.json): Stable→User, Dev→Developer, Beta→Testing, Canary→Unstable.
- [Unified platform build orchestration](docs/unified-platform-build-orchestration.md) with [machine-readable role/authority contract](integrations/unified-platform-build-orchestration.json) and [normalized build-plan schema](schemas/platform-build-plan.schema.json), coordinating ChromiumOS-native Portage/board/sysroot/kernel/image/release adapters, BDFS, KPort, KDE Neon and the planned Linux Distros Build Pipeline monorepo.
- [BDFS Blended Unified Namespace integration](docs/bdfs-integration.md) with [Stage3 BDFS engine contract](integrations/bdfs.json), [source/artifact/dm-verity schemas](schemas/bdfs/), validator, read-only namespace probe, guarded metadata-exchange publisher and fixture tests.
- [KPort integration](docs/kport-integration.md) with [pinned metadata contract](integrations/kport.json) and bidirectional BDFS exchange.
- [Chromium, GoogleChrome and ChromeOS upstream ecosystem](docs/chromium-googlechrome-chromeos-upstreams.md) with [allowlisted source catalog](integrations/upstream-ecosystem.json).
- [Browser/platform and Lacros lifecycle audit](docs/chromiumos-browser-firmware-kernel-and-lacros.md), [pinned browser/platform registry](integrations/browser-platform-engines.json), and [Lacros lifecycle policy](integrations/lacros-lifecycle.json).
- [Owned Chromium/ChromiumOS repository search inventory](integrations/owned-chromium-repositories.json) and [Qt/KDE desktop-session integration contract](integrations/desktop-session-engines.json), with security and pipeline mapping documented [here](docs/owned-chromium-desktop-integration.md).
- [Penguins-Eggs ChromiumOS capability assimilation](docs/penguins-eggs-chromiumos-assimilation.md), [capability contract](integrations/penguins-eggs/chromiumos-capabilities.json), and read-only [environment probe](scripts/chromiumos-capabilities.sh).

The owned-repository inventory is discovery-only; the four desktop/session repositories are mapped to the Qt/KDE engines with unsafe legacy session installation quarantined. The Git-source engines define contracts and validators; they do not claim to build or install Chromium or ChromiumOS. A small read-only Qt 6/KF6 metadata viewer prototype is in `apps/chromiumos-kde-control-plane` and is compiled in CI. KPort is a pinned metadata-only downstream integration, not a ChromiumOS image builder or replacement for Portage. The upstream ecosystem catalog classifies the requested GitHub organizations and repositories without bulk-cloning them; Chromium and ChromiumOS source authority remains with their canonical googlesource repositories.

Headless Chromium is an additional host-side automation/test capability. Unified headless Chrome is the default; legacy `chrome-headless-shell` is compatibility-only. Puppeteer, Playwright, the Rust `headless_chrome` client and Browserless are optional adapters, not installed dependencies. Runtime launch and remote debugging remain disabled until a sandboxed runner and immutable browser artifact pass the documented gates.

## Install

```bash
git clone https://github.com/Interested-Deving-1896/chromiumos-stage3.git
cd chromiumos-stage3
```

## Usage

Review the documentation and pinned manifests before enabling any integration. No source-discovery contract authorizes execution of third-party scripts, installation, device mutation, firmware flashing, vboot signing or enrollment operations.

## Mirror chain

This repository is maintained at [Interested-Deving-1896/chromiumos-stage3](https://github.com/Interested-Deving-1896/chromiumos-stage3) and mirrored through OpenOS-Project-OSP and OpenOS-Project-Ecosystem-OOC by [fork-sync-all](https://github.com/Interested-Deving-1896/fork-sync-all).

## License

[GPL-3.0](https://github.com/Interested-Deving-1896/chromiumos-stage3/blob/main/LICENSE) © 2026 Interested-Deving-1896

- [Qt WebEngine, QtCef and QmlWeb assimilation](docs/qt-webengine-qtcef-qmlweb.md) with [machine-readable technology and pipeline contract](integrations/qt-embedded-web-engines.json). Qt WebEngine is the primary Qt browser-engine path but the owned fork requires refresh against canonical Qt upstream. QtCef is a separate, legacy Windows/CEF sample and remains quarantined; QmlWeb is an older JavaScript QML-in-browser compatibility layer, not a browser engine. Neither is automatically built, installed or launched.
- [Migration & Reverse Engineering Engine](docs/migration-reverse-engineering-engine.md) with [machine-readable pipeline contract](integrations/migration-reverse-engineering-engine.json). MREE maps canonical Chromium and ChromiumOS source into reviewable Qt 6/KDE 6 frontend, native-service backend-adapter and headless profiles; it does not blindly rewrite source or replace native build/runtime authority.

The ChromiumOS-stage3 BDFS engine targets the BDFS Blended Unified Namespace. Stage3↔BDFS exchange is bidirectional, and KPort returns package/dependency and hardware-compatibility metadata for BDFS revalidation; the current implementation is contract- and fixture-tested, not a live connector.

The Stage3 BDFS integration is pinned to the BDFS blended filesystem implementation and recognizes its kernel `bdfs_blend` and userspace FUSE-overlay backends. Stage3 only inspects an existing BDFS-managed mount; it does not mount, unmount or mutate the namespace.

The optional BDFS exchange publisher writes only typed JSON metadata into pre-existing BDFS namespace exchange directories, and only with an explicit `--confirm-write` flag. It never overwrites records or promotes quarantined data.

- [Ash, Aura, MUS/Mash, Pychrome and ChromiumOS serving-build integration](docs/ash-aura-mus-pychrome-serving-builds.md) with [machine-readable architecture and safety contract](integrations/ash-aura-mus-pychrome-serving-builds.json). Ash remains the separately selectable ChromeOS compatibility shell while Plasma 6 is the Stage3 default; Aura remains a Chromium windowing foundation; MUS/Mash is historical; Pychrome is a license-unverified PyQt5 browser prototype in quarantine; Chromium Dash serving builds are a read-only device/build reference, not a source manifest or flashing authorization.
- [KDE Union Engine: Chromium graphical stack and Plasma Nano-first migration](docs/kde-union-engine-chromium-graphics-input.md) with [machine-readable input, graphics, Ozone and Plasma promotion contract](integrations/kde-union-engine-chromium-graphics-input.json). KDE Plasma/KWin is the Stage3 desktop target; Plasma Nano is the first qualification profile. Chromium Ozone, native input and GPU/rendering boundaries are retained and adapted rather than blindly replaced.
- [KDE Union Browser: Falkon, Angelfish and Plasma Browser Integration](docs/kde-union-browser-falkon-angelfish.md) with [machine-readable browser capability and upstream/fork audit contract](integrations/kde-union-browser.json). Chromium remains the primary full-browser engine; Falkon supplies desktop QtWebEngine/KDE UX references, Angelfish supplies Kirigami/Qt Quick adaptive/mobile UX references, and Plasma Browser Integration supplies the browser-to-Plasma bridge after protocol and security qualification. The user forks are not assumed current mirrors; GitHub commit comparisons show the sampled fork tips are ancestors of sampled upstream commits and lag those samples by 169 (Falkon), 168 (Angelfish) and 260 (Plasma Browser Integration) commits; full tree/license/security audit remains required.

- [Chromium release-branch lifecycle](docs/chromium-release-branch-lifecycle.md) with [M160 release intake record](integrations/chromium-release-branch-lifecycle.json), schema, fail-closed validator, regression tests and CI. Each reviewed mailing-list branch announcement becomes structured release evidence; component branch labels are not commit pins, and the email's 24-hour Canary/Dev soak plus explicit approval remain mandatory. Gmail parsing, automated cherry-picking, merges and release signing are disabled.

- [ChromiumOS Stage3 Release Lifecycle Engine](docs/chromiumos-release-lifecycle.md) with [machine-readable OS release contract](integrations/chromiumos-release-lifecycle.json), schema, fail-closed validator, regression tests and CI. It owns ChromiumOS manifest/project-lock, Portage, kernel/toolchain, board, image/update/recovery and channel qualification. It records the current ChromeOS two-week branch/four-week Stable cadence, even-milestone Stable promotion, 12-milestone LTS interval, LTC stabilization track, platform-vs-browser version separation and CQ/board release pipeline as upstream reference policy; Stage3 LTS/LTC mapping remains unset. It consumes only the separately qualified Chromium/DEPS lock; Chrome milestones and Chromium Dash branch data never define an OS release. Builds, device changes, firmware, vboot signing, publication and channel promotion remain disabled.

- [Public Chromium mailing-list intake](docs/chromium-public-mailing-list-intake.md) with [machine-readable contract](integrations/chromium-public-mailing-list-intake.json), schema, bounded read-only public Google Groups archive fetcher, fixture tests and manual GitHub Actions workflow. It consumes `chromium-dev` for browser lifecycle discovery and `chromium-os-dev` for ChromiumOS platform/release discovery without Gmail access, mailbox credentials, subscriptions or posting. Public archive HTML is best-effort; no supported public conversation-query API is assumed, no full-history crawl or scheduled polling is enabled, and messages remain untrusted discovery evidence requiring corroboration.

- [Chromium Dash active branch intake](scripts/fetch-chromium-dash-branches.py) with [normalized snapshot schema](schemas/chromium-dash-branches.schema.json), offline parser tests and a read-only GitHub Actions workflow. It fetches active branched milestone metadata on PR validation or manual dispatch and uploads a 14-day artifact; no schedule, Gmail access, commit, cherry-pick or promotion is enabled. Branch refs are not commit pins.
