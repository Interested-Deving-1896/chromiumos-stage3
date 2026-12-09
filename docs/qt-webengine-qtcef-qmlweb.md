# Qt WebEngine, QtCef and QmlWeb assimilation

## Purpose and architectural decision

The three supplied repositories are now recorded as separate technology tracks. They are not interchangeable:

- **Qt WebEngine** is the primary Qt-native browser engine/embedding path. It packages a Qt-maintained Chromium snapshot and Qt-specific patch set. The Qt WebEngine release, not an arbitrary Chromium checkout, determines the compatible Chromium source revision.
- **QtCef** is an older Qt application integration with Chromium Embedded Framework (CEF). CEF is a distinct embedding runtime, not Qt WebEngine. The inspected example targets Qt 5.15.2/MSVC 2019 on Windows and contains preassembled Windows binary ZIPs. It is retained as historical reference only.
- **QmlWeb** is a JavaScript implementation of a subset of QML running inside an existing web browser. It is not Chromium, not a browser engine, and not a native Qt QML runtime. It may be evaluated later as an isolated compatibility/prototype fixture, not as the Stage3 browser foundation.

The machine-readable policy is [`integrations/qt-embedded-web-engines.json`](../integrations/qt-embedded-web-engines.json).

## Repository audit

| Repository | Inspected revision | Observed technology / license | Disposition |
|---|---|---|---|
| [qtwebengine](https://github.com/Interested-Deving-1896/qtwebengine) | `00492b7d4f895901e19476ac7373409daba488c7` | Qt WebEngine fork; GitHub metadata says BSD-3-Clause; repository also contains REUSE metadata and Chromium third-party license inventory | Primary track, but refresh required |
| [QtCef](https://github.com/Interested-Deving-1896/QtCef) | `7384b99933d1a689b310633b719d6eeb51a7166e` | Qt 5.15.2/MSVC 2019 sample; MIT example license; CEF binaries have separate provenance/licensing | Historical reference/quarantine |
| [qmlweb](https://github.com/Interested-Deving-1896/qmlweb) | `8ab70c9b6d48b33c426cdbd018dd8030e838eba9` | QML-to-JavaScript browser library, package version 0.3.0, MIT; legacy Babel/Gulp/Puppeteer toolchain | Experimental legacy reference/quarantine |

### Qt WebEngine: refresh before adoption

The owned fork's inspected commit records Chromium base **134.0.6998.208** and security patches through **139.0.7258.67**. Its latest observed commit is dated 2025-08-19, while the canonical `qt/qtwebengine` parent had newer activity observed on 2026-12-07. Therefore the owned fork is stale relative to upstream and must not be treated as a current, secure browser runtime.

The fork's `src/3rdparty` Chromium submodule and Qt module dependencies must be resolved to immutable commits. A future refresh must record the Qt release/tag, exact Chromium submodule SHA, Qt module dependency SHAs, toolchain, patches, REUSE/license data and all Chromium third-party notices. The top-level repository license alone is not sufficient to establish redistribution rights for the entire Chromium payload.

### QtCef: separate CEF track

The sample README explicitly targets Desktop Qt 5.15.2 with MSVC 2019. Its committed binary archives are Windows x86/x86-64 bundles. Do not extract, execute, package, or reuse these archives for ChromiumOS/Linux. A future CEF option would need a fresh CEF branch/version, supported Linux/ChromiumOS host qualification, reproducible binary/source provenance, sandbox and process-model review, and a complete license audit. It must remain an optional alternative, not be mixed into the Qt WebEngine source tree.

### QmlWeb: browser-side QML compatibility

QmlWeb documents that it implements QML using JavaScript and browser APIs, with only approximate Qt module support. The inspected package is version 0.3.0 and includes old Babel 6, Gulp 4 and Puppeteer 1.1.0 development dependencies. Its use of Puppeteer does not make it a Chromium engine. Any future evaluation must refresh and pin the dependency graph, audit npm transitive dependencies, test QML compatibility explicitly, and run browser tests in an isolated unprivileged environment.

## Pipeline integration

Only Qt WebEngine is mapped as the primary browser-engine dependency for:

- Chromium Browser Git-Source-to-Qt;
- ChromiumOS Git-Source-to-Qt developer tooling;
- Chromium Browser Git-Source-to-KDE;
- ChromiumOS Git-Source-to-KDE developer tooling;
- the Qt-facing browser and developer UI integrations.

QtCef is not enabled in any pipeline. QmlWeb is not enabled as a browser engine; it is reserved for possible separate QML-web compatibility experiments. Neither is a replacement for ChromiumOS Ash/Chrome or native QML/Qt.\n\nHeadless Chromium automation is intentionally separate: it uses the canonical Chromium headless runtime and does not depend on Qt WebEngine. Qt/QML may provide its control plane or reporting UI, but headless browser execution must not be coupled to the Qt WebEngine Chromium snapshot.

## ChromiumOS boundaries

This is a host-side/developer/application integration. ChromiumOS remains authoritative for its `repo` manifest, GN/Ninja, Portage/eBuild, board configuration, kernel, firmware, verified boot, recovery, A/B updates and rollback. Qt/KDE applications do not replace Ash, Chrome or ChromiumOS system UI.

All source/build/runtime actions remain disabled in this increment. No clone, build, browser launch, install, device mutation, firmware flash, partition write, enrollment or production vboot signing is authorized by these metadata records.

## Next qualification gates

1. Refresh the owned Qt WebEngine fork against canonical Qt upstream and select a supported Qt release.
2. Pin its Chromium submodule and all Qt dependencies; produce a machine-readable source lock and patch inventory.
3. Audit REUSE, Chromium third-party notices, transitive dependencies and redistribution obligations.
4. Compare the selected Qt WebEngine Chromium base/security patch level with the intended Chromium/ChromiumOS source line; reject mismatches.
5. Build only in an isolated, unprivileged, reproducible runner after the source and toolchain locks are reviewed.
6. Keep QtCef quarantined unless a current supported CEF release and Linux target are independently qualified.
7. Keep QmlWeb experimental until its dependency stack and QML compatibility are refreshed and tested.

The contract validator and tests run offline; they do not fetch or execute these upstream projects.


## Updated Qt WebEngine upstream alignment (2026-12-08)

The detailed Qt-first ownership model and current upstream comparison are maintained in [Qt-first Chromium Web Platform and rendering architecture](qt-first-chromium-web-platform.md) and [its machine-readable contract](../integrations/qt-first-chromium-web-platform.json). The sampled owned-fork `dev` head is an ancestor of canonical `qt/qtwebengine:dev`; canonical upstream is 655 commits ahead and zero behind in the inspected comparison. The canonical `CHROMIUM_VERSION` now reports 146.0.7680.216, while the owned fork reports 134.0.6998.208 with patches through 139.0.7258.67. This reinforces the existing quarantine: do not build from the stale fork or force-update its current branch. Refresh on a separate review branch and preserve the Qt release, Chromium submodule, Qt module dependencies, toolchain, patch inventory and license/security evidence as one compatibility tuple.

Qt/QML/KDE Union is the Stage3 product UI default; Blink/V8 and Chromium's Skia/cc/Viz/GPU path remain authoritative for web content and rendering. This downstream UI decision does not change Qt WebEngine's matched-release requirement or authorize replacing the ChromiumOS source/build/runtime authorities.
