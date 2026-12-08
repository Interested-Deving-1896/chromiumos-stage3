# ChromiumOS adjacent-project integration plan

This plan records the 20 requested repositories in [`integrations/chromiumos-projects.json`](../integrations/chromiumos-projects.json). It is an integration inventory, not a vendoring instruction. Each project keeps its own upstream, license, release cadence and maintenance boundary.

## Integration layers

| Layer | Projects | Intended responsibility |
|---|---|---|
| Developer workflow | `cro3` | Human-facing checkout, build, test and DUT/Servo workflow frontend |
| Build system | `cros-bazel` | Evaluate Bazel build backend alongside the existing ChromiumOS/Portage flow |
| Platform source | `crosh`, `chromiumos-platform2-daily-mirror` | Reviewed platform2 source inputs through the ChromiumOS manifest |
| Kernel and drivers | `Cross-compile-kernel-drivers` | Isolated cross-build adapter for target-matched, signed kernel modules |
| Firmware and EC | `cros-firmware-builder`, `crosec-rs`, `scripts` | Isolated firmware build, EC tooling and explicitly opt-in maintenance |
| Guest integration | `cros-guest-tools` | Optional packages for supported Fedora guests |
| Recovery and metadata | `crosdl`, `chromeos-update-directory`, `cros-updates`, `crosreleasenotifier` | Download frontend, validated metadata, informational catalog and host notifications |
| Experimental boot | `CrOS-Flex-NestedGPT` | Separate experimental profile; never the default ChromeOS boot path |
| Recovery-image modification | `RecoMod` | Quarantined, metadata-only review until provenance and mutation safety are qualified |

## Headless browser automation

[Headless Chromium automation](headless-chromium-automation.md) is a host-side testing and rendering service contract, shared by the Chromium Browser and ChromiumOS Qt/KDE developer pipelines. Chromium's canonical source remains googlesource; CDP is the control protocol. Puppeteer is the primary JavaScript client candidate, Playwright is the alternative where context isolation or cross-browser coverage is useful, and Rust `headless_chrome` is an optional client. Browserless is an optional remote-provider adapter and is not required.

The architecture defaults to unified Chrome headless; the separate `chrome-headless-shell` binary is retained only for explicit legacy compatibility. All four Qt/KDE consumers remain disabled until an immutable browser binary, unprivileged sandboxed runner, loopback-only CDP, temporary profiles, egress policy, resource/time limits and cleanup tests are qualified. This integration does not replace Ash/Chrome, ChromiumOS native build systems or system UI.

## Operating rule

Discovery metadata is not execution permission. Before any upstream source becomes a build input, resolve immutable revisions, verify provenance and licensing, pin dependencies, and run tests in an isolated environment. Preserve ChromiumOS native source, build, firmware, verified-boot, recovery and update authority.

## Qt embedded web technologies

[Qt WebEngine, QtCef and QmlWeb assessment](qt-webengine-qtcef-qmlweb.md) records the three technologies separately. Qt WebEngine is the only primary Qt browser-engine track and requires an upstream refresh, exact Chromium submodule/dependency pins and license/security review. QtCef remains a historical Windows-targeted CEF reference; QmlWeb remains an experimental browser-side QML implementation, not a browser engine or native Qt runtime. Neither is enabled for automatic build or execution.


## Migration & Reverse Engineering Engine

The [Migration & Reverse Engineering Engine](migration-reverse-engineering-engine.md) coordinates immutable source acquisition, static reverse-engineering inventories, semantic classification, reviewable Qt 6/KDE 6 adapters, frontend/backend/headless profile assembly and isolated qualification. It is linked into the Qt and KDE source-engine contracts and the headless pipeline. It preserves Chromium GN/Ninja/depot_tools/DEPS and ChromiumOS repo/Portage/board/Ash/Chrome/boot/update authority. Analysis is read-only; automatic rewrites, builds, installs, device mutation and signing remain disabled.


## BDFS Blended Unified Namespace and KPort exchange

The [ChromiumOS-stage3 BDFS engine](bdfs-integration.md) targets the BDFS Blended Unified Namespace. Stage3 submits immutable source/artifact candidates to BDFS and consumes BDFS qualification results and verified content-addressed artifact descriptors. KPort exchanges downstream package/dependency and hardware-compatibility metadata in both directions through BDFS-reviewed contracts. BDFS remains authoritative for namespace objects, provenance and trust promotion; ChromiumOS remains authoritative for Portage/eBuild, boards, boot, firmware and updates. Live ingestion, builds, installation and filesystem/device mutation remain gated.
