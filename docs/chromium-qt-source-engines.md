# Chromium and ChromiumOS Git-source-to-Qt engines

## Purpose

Stage3 now defines two related but separate integration contracts:

1. **Chromium Browser Git-Source-to-Qt** — a Qt-facing browser-engine development and embedding path tied to the Chromium snapshot selected by a compatible Qt WebEngine release.
2. **ChromiumOS Git-Source-to-Qt** — a Qt 6 developer control-plane/source-explorer for the ChromiumOS manifest, board metadata and approved build workflows.

The machine-readable contract is [`integrations/qt-source-engines.json`](../integrations/qt-source-engines.json). These contracts are declarative. They do not fetch, compile, install or execute upstream code.

## Why two engines

Chromium Browser and ChromiumOS have different source and build authorities.

| Concern | Chromium Browser engine | ChromiumOS engine |
|---|---|---|
| Canonical source | `https://chromium.googlesource.com/chromium/src` | `https://chromium.googlesource.com/chromiumos/manifest` |
| Source resolution | depot_tools, `fetch`, `gclient`, DEPS | `repo` manifest and per-project revisions |
| Qt role | Qt WebEngine-compatible Chromium snapshot and Qt APIs | Qt 6 source explorer/control-plane and workflow frontend |
| Native build authority | Chromium GN/Ninja and the Qt WebEngine release's pinned Chromium integration | ChromiumOS `repo`, GN/Ninja, Portage and board workflows |
| First output | source/dependency lock and Qt compatibility descriptor | manifest/project lock and Qt source/workflow descriptors |

A generic Chromium revision must not be assumed to build with an arbitrary Qt WebEngine release. Qt WebEngine maintains a Chromium integration with a specific snapshot and patch set; the adapter must follow that compatibility pairing rather than grafting a current Chromium checkout into an unrelated Qt release.

## Chromium Browser Git-Source-to-Qt

The engine should:

- resolve the canonical Chromium source to an immutable commit;
- use the supported depot_tools workflow and record the resolved DEPS dependency revisions;
- identify a Qt WebEngine release whose Chromium snapshot and patch set match the selected source;
- produce a Qt-facing compatibility record and source descriptor;
- retain Chromium's GN/Ninja build system and Qt WebEngine's own integration/build conventions;
- record licenses, notices, provenance, toolchain and source digests.

Qt WebEngine is the preferred supported Qt integration track. A standalone Qt browser application can consume Qt WebEngine APIs, but that application is a separate layer from the Chromium browser source itself. CEF is another distinct embedding technology and must not be treated as interchangeable with Qt WebEngine.

## ChromiumOS Git-Source-to-Qt

The engine should expose ChromiumOS source and workflow metadata through a Qt 6 application/control-plane. The Qt application can browse:

- manifest revisions and project locks;
- board, architecture and release metadata;
- source provenance and license records;
- approved build/test workflow descriptors;
- capability and validation reports.

The Qt layer should consume normalized, read-only JSON and invoke only explicitly allowlisted CLI adapters. It must not rewrite the canonical manifest, bypass `repo`, replace GN/Ninja/Portage, or become a new boot/image/signing authority.

This is a developer-tool integration. It does **not** mean replacing Chrome, Ash, ChromiumOS system UI, the window manager, or the device's verified boot path with Qt.

## Phoronix Chromium Qt WIP disposition

The supplied Phoronix article was published on 2022-04-14. It reported early Qt platform-support Gerrit changes, explicitly marked `DO NOT LAND` and work in progress. Those patches are retained as historical research references only. They are not a supported baseline and must not be blindly applied.

## Existing Interested-Deving-1896 repositories

The registry records immutable inspected commits for:

- `qt-chromium-based-browser` — browser application reference; observed commit is from 2021.
- `qt5-qtwebengine` — QtWebEngine packaging/source integration reference; observed commit is from 2025 and requires current upstream refresh and license review.
- `ChromiumUpdaterQt` — updater reference; observed commit is from 2016 and is historical.
- `QtCef` — Qt/CEF integration reference; observed commit is from 2021 and is a separate CEF path.

These are source references, not approved dependencies. The age of a repository's inspected commit is not proof that its branch is current, compatible or secure. Before any code is adopted, refresh against canonical upstream, inspect its complete tree and build process, verify licenses/notices, review dependencies and pin the exact selected commit.

## Staged implementation

1. **Contract and validation (this increment):** record canonical sources, Qt roles, source-lock requirements, historical references and non-goals. Validate the registry in CI without network access.
2. **Read-only source resolver:** add explicit source/revision inputs and emit immutable source descriptors. Do not execute repository-provided hooks or build scripts.
3. **Qt adapter prototypes:** create a small Qt 6 metadata browser/control-plane consuming fixture JSON; keep it separate from Chromium and ChromiumOS build logic.
4. **Chromium/Qt compatibility resolver:** map a selected Qt WebEngine release to its exact Chromium revision and patch set; reject mismatches.
5. **Isolated build integration:** add reproducible, unprivileged builds only after source/dependency/license locks and runner isolation are reviewed.
6. **Board and image integration:** ChromiumOS artifacts remain gated by the existing vboot, signed A/B, rollback, recovery, firmware and board validation requirements.

## Current status and safety

The two engines are at **contract-only** stage. This increment does not clone upstream repositories, execute third-party scripts, build Chromium or ChromiumOS, install Qt packages, create images, flash devices, change firmware, or access production signing keys. No Qt application binary is claimed to have been built.

The existing legacy Stage3 build remains hard-disabled. The Qt engines must not be used as a reason to re-enable it.

## Qt WebEngine source qualification

The owned Qt WebEngine fork, separate QtCef sample and QmlWeb browser-side QML library are assessed in [the embedded web technology integration record](qt-webengine-qtcef-qmlweb.md). Only Qt WebEngine is the primary browser-engine integration; its owned fork is stale relative to canonical Qt upstream and must be refreshed and version-paired before use. QtCef and QmlWeb are not substitutes for Qt WebEngine.
