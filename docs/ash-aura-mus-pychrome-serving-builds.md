# Ash, Aura, MUS, Pychrome and ChromiumOS serving-build integration

## Purpose

This integration records how ChromiumOS's native desktop/windowing architecture, the Stage3 Qt/KDE desktop target, the owned Pychrome experiment and Google's device-serving build catalogue fit together. These are related but distinct layers: a browser UI toolkit is not a desktop shell, a window manager is not a browser, and a published device build is not a source checkout.

## 1. Architecture: Aura, Ash and MUS

### Aura

Aura is Chromium's low-level windowing and event/compositor framework: window hierarchies, event targeting/dispatch, focus/activation and compositor integration. It is a platform foundation used by Chromium UI components, not a complete desktop environment.

The historical Aura design documents are useful conceptual references, but the Aura overview index notes that the original one-page design document has obsolete implementation details. Stage3 must use the checked-out Chromium revision's current source, DEPS, BUILD.gn, public headers and tests as implementation authority.

### Ash

Ash is the ChromeOS system shell/window manager ("Aura Shell"). It uses Chromium Views and Aura, and provides ChromeOS desktop features such as shelf/taskbar, system tray, app menu, wallpaper, window decorations and login screens. Current //ash/README.md describes Ash as a Views-based shell backed by Aura and restricts external consumers to supported public interfaces under //ash/public, subject to DEPS and OWNERS.

Ash is not merely an app and not a synonym for Aura. It is the higher-level ChromeOS shell built on top of lower-level windowing primitives.

### MUS / MUS+Ash / Mash

MUS (the historical Mandoline UI Service / window service) and Mash (Mojo Ash) were efforts to separate window management/system shell from the Chrome browser process using Mojo IPC and service/process boundaries. The Chromium //ash/README.md historical notes state that the Mash project stopped around April 2019. Therefore the supplied chromium.org/developers/mus-ash/ page is historical architecture and design rationale, not evidence that the old Mash runtime remains the current ChromeOS architecture.

Stage3 should preserve the lessons—clear ownership boundaries, explicit public APIs, process isolation where justified, asynchronous IPC and independently testable services—but must not revive old --mus, --mash or --enable-features=Mash instructions as a current implementation plan. Any modern out-of-process integration must be based on current Mojo interfaces/services in the pinned Chromium source revision and current ChromeOS service architecture.

## 2. Stage3 desktop policy and coexistence

- **Default Stage3 interactive desktop:** KDE Plasma 6.
- **Native Stage3 UI/application framework:** Qt 6, QML, Qt Quick, KDE Frameworks 6 and Kirigami where appropriate.
- **ChromiumOS compatibility/reference shell:** Ash, retained as a separately selectable and testable session during migration.
- **Aura:** preserved where required by Chromium/Ash and Chromium UI components; not replaced by Qt.
- **MUS/Mash:** historical reference only unless a current pinned source revision proves a maintained successor/API that is appropriate to consume.

KDE Plasma and Ash are alternative shell/session implementations. Stage3 must not attempt to run both as competing owners of the same display, input, compositor or session lifecycle. During migration, provide explicit session selection and separate launch/session contracts. Shared OS services should be consumed through stable service APIs rather than shell-private headers.

The migration inventory must map Ash-owned capabilities (window management, shelf/launcher, status area, login/lock, accessibility, display, input, power/session integration) to the corresponding Plasma/KDE or Stage3 components. Gaps remain explicit until implemented and tested. Keep Ash until functional parity and board qualification pass; do not delete or silently disable it as part of a documentation-only change.

## 3. Pychrome repository assessment

Repository: https://github.com/Interested-Deving-1896/Pychrome  
Declared parent: https://github.com/DEV1234simple/Pychrome

The inspected repository is a very small fork (GitHub reports a 4 KB repository, default branch main, no declared repository license, and last source push in May 2022). Its README asks users to install PyQt5 and QtWebEngineWidgets. Its main.py is a minimal PyQt5 QMainWindow containing a QWebEngineView, a toolbar with back/forward/reload/home, and a URL field. It loads a fixed HTTP home URL and the source calls the Qt event loop twice. It is a small browser-window demonstration, not a ChromiumOS port, browser engine, system shell or production browser.

Recommended role:
- retain it as a quarantined prototype/reference for a Python + Qt WebEngine application shell;
- audit fork ancestry and source differences against DEV1234simple/Pychrome before treating the fork as a maintained downstream;
- modernize only in a dedicated branch after checking the exact Qt/PyQt/Python/QtWebEngine compatibility matrix;
- default the home URL to HTTPS and validate/normalize navigation input;
- use Qt WebEngine's security controls and Chromium sandbox/process model; do not weaken sandboxing to make the demo run;
- add tests for URL parsing, navigation, downloads, permissions, profiles, certificate errors, external protocol handling and lifecycle;
- package against the Stage3 Qt 6 runtime only after a Qt6/PyQt6/PySide6 port is proven. The inspected code is PyQt5 and must not be represented as Qt6-ready;
- do not use it to replace Chromium/Chrome, Qt WebEngine, Ash, Aura or Plasma.

No repository-level license was declared in GitHub metadata and no LICENSE file was present in the inspected root listing. Treat reuse as license-unverified until the upstream repository's complete license/notice history is checked. PyQt and Qt WebEngine have their own licensing and third-party notice obligations; those do not automatically license this fork's application code.

## 4. ChromiumOS serving builds dashboard

Reference: https://chromiumdash.appspot.com/serving-builds?deviceCategory=ChromeOS

Treat this dashboard as a read-only operational reference/catalog for ChromeOS device-serving builds. It is useful for identifying device/board build availability and comparing serving versions/channels, and for building a test matrix that reflects actual device support and rollout state.

It is not:
- the canonical ChromiumOS source manifest;
- a replacement for Chromium DEPS, GN/Ninja, Portage/eBuild or board sysroots;
- a source of permission to flash, recover, enroll, sign or update a physical device;
- proof that a listed image is compatible with a Stage3 downstream image.

A future dashboard adapter should use a documented/public data endpoint where available, record retrieval time and raw response digest, normalize device/model/board, channel, milestone/version, build identifier, serving/eligibility status and artifact/recovery URL metadata, and retain the original source record. Validate the schema and URLs; do not execute downloaded artifacts. If the dashboard's interface or undocumented endpoint changes, fail closed and report stale/unavailable data rather than guessing.

Use the catalogue to:
1. identify representative boards and devices for the Stage3 qualification matrix;
2. correlate upstream ChromeOS serving versions with pinned Chromium/ChromiumOS source revisions when reliable mapping exists;
3. choose safe VM/board test targets and track upstream support/serving status;
4. compare Stage3 build provenance and package compatibility against an explicit upstream baseline.

All image download, recovery media creation, firmware update, flashing, verified-boot signing and device enrollment remain separately gated operations. This integration is metadata-only.

## 5. Required implementation and qualification

1. Pin the Chromium source revision and capture current //ash/README.md, //ash/public, Aura, Views, Mojo service and relevant GN/DEPS boundaries from that exact checkout.
2. Produce an Ash-to-Plasma capability map with owners, public API dependencies, tests and migration status.
3. Keep Aura/Ash native build/test targets intact for compatibility testing; use Ash unit tests and session/board tests where available.
4. Mark the 2015–2019 MUS/Mash documents as historical and prohibit use of their old launch flags as current operational instructions.
5. Add a Pychrome source record and license-unverified quarantine status; no runtime inclusion until Qt6 port, security review and tests pass.
6. Add a serving-build catalogue schema/adapter design with immutable retrieval evidence, staleness handling and metadata-only permissions.
7. Run static validation in CI. Do not run untrusted repository scripts, fetch/execute device images, flash hardware or enable production signing.

## Current status

This increment records the architectural roles and safe integration boundaries. Pychrome was inspected at repository metadata, root listing, README and main.py level. No Pychrome code was changed or built. The serving-build dashboard was identified as a device/build reference; no undocumented API has been assumed and no automated live ingestion has been enabled. The complete Ash/Aura/Mojo implementation inventory and board qualification remain future work against a pinned Chromium source checkout.
