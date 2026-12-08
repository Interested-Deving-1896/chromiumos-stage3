# Chromium and ChromiumOS Git-source-to-KDE engines

## Purpose

Stage3 defines two KDE-facing developer/application integration contracts:

1. **Chromium Browser Git-Source-to-KDE Engine** — a KDE browser application or shell built on the supported Qt WebEngine integration, paired with the exact Chromium snapshot and patch set selected by that Qt WebEngine release.
2. **ChromiumOS Git-Source-to-KDE Engine** — a KDE Plasma 6/KF6 host-side source explorer and developer control-plane for ChromiumOS manifests, boards, source provenance and approved workflows.

The machine-readable contract is [`integrations/kde-source-engines.json`](../integrations/kde-source-engines.json). These contracts are declarative; they do not fetch, compile, install or execute upstream source.

## Keep the Chromium layers distinct

The Chromium source tree is not itself a KDE application. The browser engine, Qt WebEngine integration, and KDE application shell are separate layers:

- Chromium Browser source is resolved through depot_tools, `fetch`, `gclient` and pinned DEPS inputs.
- Qt WebEngine supplies the supported Qt embedding API and controls its compatible Chromium snapshot/patch set.
- A KDE application can use Qt WebEngine and KDE Frameworks 6 facilities such as KIO, KConfig and global shortcuts where appropriate.
- Chromium's native GN/Ninja build and Qt WebEngine integration remain authoritative. KDE build tools do not replace them.

An arbitrary Chromium revision must not be grafted onto an unrelated Qt WebEngine release. A future compatibility resolver must reject mismatched snapshots and record every source, patch, toolchain and license input.

## ChromiumOS Git-Source-to-KDE

The KDE Plasma 6/KF6 application is a **host-side developer tool**, preferably usable from a KDE Neon developer environment. It can present:

- pinned manifest/project revisions and source provenance;
- board, architecture and release metadata;
- capability and validation reports;
- approved build/test workflow descriptors;
- KPort package/component metadata where separately qualified.

It consumes normalized read-only JSON and invokes only explicit allowlisted CLI adapters. ChromiumOS remains authoritative for `repo`, GN/Ninja, Portage/eBuild, board configuration, kernel, firmware, verified boot, recovery, A/B updates and rollback.

This is not a proposal to replace Ash, Chrome, the ChromiumOS system UI, device shell, or the verified boot chain with KDE Plasma.

## Staged implementation

1. **Contract and validation:** pin roles, source authorities, output schemas and safety boundaries; validate offline in CI.
2. **Read-only model layer:** normalize manifest, project, board and provenance metadata into versioned JSON.
3. **KDE 6/KF6 prototype:** a small Qt 6/KF6 host-side metadata explorer now reads the KDE, Qt and KPort JSON contracts. CI configures and compiles it; it is read-only and exposes no privileged device controls.
4. **Allowlisted workflow adapters:** expose status, validation and explicitly approved developer commands without changing canonical build semantics.
5. **Artifact integration:** consume only verified, typed artifacts with source/license/provenance records; keep image, firmware and signing operations outside the KDE UI.
6. **Packaging and compatibility:** qualify Qt WebEngine/Chromium pairings and supported KDE Neon host targets before enabling build jobs.

## Safety and current status

The KDE control-plane has a **read-only metadata-viewer prototype**; the two Git-source engines themselves remain contract-only. The prototype reads pinned local JSON contracts and does not fetch upstream source or execute build commands. Automatic source builds, installs, device mutation and vboot/firmware signing are disabled. No ChromiumOS system UI replacement, device flashing, enrollment, firmware operation or production signing-key access is permitted. The existing legacy Stage3 build remains hard-disabled.

## Browser engine qualification

KDE browser/application integration consumes the Qt WebEngine track selected by the [embedded web technology contract](qt-webengine-qtcef-qmlweb.md). QtCef remains a separate quarantined legacy CEF sample, and QmlWeb is a browser-side QML compatibility library, not a browser engine. Neither is enabled as a KDE browser engine.
