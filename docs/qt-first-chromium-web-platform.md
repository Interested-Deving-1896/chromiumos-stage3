# Qt-first Chromium Web Platform and rendering architecture

## Decision

ChromiumOS-stage3 adopts Qt 6, QML, Qt Quick, KDE Frameworks 6 and KDE Union as the default application/UI/integration architecture across the Stage3 product. This includes browser chrome, system UI, settings, menus, tabs, dialogs, downloads, permission UX, accessibility surfaces, adaptive layouts and KDE desktop integration.

This is a downstream product policy. It does not claim that upstream Chromium or ChromiumOS uses Qt/KDE as its default UI.

## Rendering and web-platform authority

The word "Qt-first" must not be interpreted as replacing Blink or rewriting the web platform in QML.

- **Blink remains authoritative** for web-platform implementation: DOM, HTML, CSS, style, layout, paint invalidation, web-facing lifecycle and standards behavior.
- **V8 remains authoritative** for JavaScript execution and its integration with Blink.
- **Chromium remains authoritative** for browser process architecture, sandboxing, site isolation, network/service processes, permissions, storage, downloads, accessibility integration, GPU process and security boundaries.
- **Skia, cc and Viz remain the Chromium content-rendering/compositing path**, with the GPU process and Chromium's supported graphics abstractions.
- **Qt WebEngine is the preferred Qt-facing Chromium integration** for embedded browser surfaces and Qt/QML applications. It exposes supported Qt APIs around a Qt-maintained Chromium snapshot and patch set. Its Chromium revision must be consumed as a matched Qt WebEngine release, never assumed to equal the ChromiumOS source revision.
- **Qt Quick/QML renders product UI**, not arbitrary web pages. Web content remains rendered by Blink/Chromium. Qt Quick and Chromium/Viz may have separate render loops and GPU resource lifetimes; interop requires explicit platform support, synchronization, color-space and buffer-lifetime qualification.
- **KDE Union (KUE)** provides capability contracts, adapters, lifecycle/policy coordination, diagnostics and conformance across Qt WebEngine, Chromium browser services, Plasma and KWin. KUE is not a replacement web engine, browser process, GPU compositor or window manager.

## Intended UI ownership

| Surface | Default owner |
|---|---|
| Browser frame, tabs, navigation, toolbar, menus and adaptive shell | Qt 6 / QML / Qt Quick / KDE Union |
| Browser settings and product-facing preferences | Qt/QML and KDE Frameworks |
| Web page DOM, HTML/CSS, layout, paint and standards behavior | Blink |
| JavaScript | V8 |
| Web-content rasterization and compositing | Skia / cc / Viz / Chromium GPU process |
| Browser security, profiles, storage, network and site isolation | Chromium services and process model |
| Desktop session, Wayland compositor and window management | Plasma / KWin |
| Platform display, kernel graphics, input and device foundations | ChromiumOS-native kernel, DRM/KMS, Mesa, drivers and Ozone/platform backends |

Existing Chromium Views/Aura surfaces should be migrated or adapted to Qt/QML when they are Stage3 product-facing UI and the required behavior can be preserved. Do not remove internal Chromium Views/Aura dependencies blindly: retain lower-level/internal components where Chromium requires them, and maintain a separately selectable Ash compatibility path until parity and board qualification are demonstrated.

## Qt WebEngine relationship and source alignment

Qt WebEngine is the preferred Qt-native embedding route, not a replacement for the ChromiumOS browser source graph. Qt controls its supported release, Chromium snapshot, Qt patches, dependency revisions and build recipe. Stage3 must record all of these as one immutable compatibility tuple:

1. Qt WebEngine release/tag and source commit.
2. Chromium `src/3rdparty` submodule commit and reported `CHROMIUM_VERSION`.
3. Required Qt module dependency commits from `dependencies.yaml`.
4. Qt version, CMake/GN/Ninja toolchain, target OS/architecture and build configuration.
5. Qt WebEngine patch inventory, Chromium security-fix level, REUSE/SPDX and third-party notices.
6. A compatibility assessment against the selected Chromium Browser/ChromiumOS source lock.

Never combine an arbitrary Chromium checkout with a Qt WebEngine release. Never infer security currency from a patch-version string alone; verify fixes and advisories against the actual source commits and upstream security records.

### Read-only fork snapshot (2026-12-08)

The owned repository `Interested-Deving-1896/qtwebengine` has only the `dev` branch observed in the inspected branch listing. Its sampled head is `00492b7d4f895901e19476ac7373409daba488c7` (2025-08-19). Its `CHROMIUM_VERSION` reports base 134.0.6998.208 and security patches through 139.0.7258.67.

Canonical `qt/qtwebengine` `dev` was observed at `486388002b34b70dbfe16ddabb034312a3712d13` (2026-12-08). Its `CHROMIUM_VERSION` reports base and patch level 146.0.7680.216. GitHub compare reports canonical upstream is 655 commits ahead and zero commits behind the sampled fork head; the fork head is the merge base. This establishes that the inspected fork tip is an ancestor of the sampled upstream tip, not that the fork contains downstream-only work. The compare response was capped at 300 changed-file entries, so this is not a complete patch/license review. The exact `src/3rdparty` gitlink was also inspected: canonical Qt WebEngine points to Chromium commit `8fe71d05006c5a63af9a37705e565849de4793fb`, while the owned fork points to `e94c0f365f3fb987670f082365628000bf59eb4d`.

The canonical source declares Qt 6.8 BuildInternals in its inspected top-level CMake file and pins Qt module dependencies in `dependencies.yaml`. The root GitHub repository metadata reports no single SPDX license; canonical `REUSE.toml` assigns different licenses to source/build/docs/test classes, including commercial-or-open-source alternatives. Qt WebEngine's Chromium third-party payload has its own notices. Do not treat the owned fork's GitHub BSD-3-Clause metadata as the license of every file or bundled Chromium component.

**Disposition:** refresh the owned fork from canonical Qt upstream on a dedicated review branch, preserve and classify any actual downstream-only changes, and regenerate the full source/dependency/license/security lock before any build or runtime use. Do not force-update the existing fork branch or automatically merge hundreds of upstream commits.

## Stage3 implementation sequence

1. Keep Qt/QML/KDE Union as the default Stage3 frontend and application policy.
2. Add a Qt WebEngine release resolver that selects a supported Qt release and its exact Chromium submodule/dependency tuple.
3. Add a Chromium compatibility gate comparing Qt WebEngine's Chromium base/security fixes with the selected Chromium/ChromiumOS source locks. A mismatch is a hard fail, not a warning that can be overridden silently.
4. Build a Qt/QML browser shell prototype using supported Qt WebEngine APIs; preserve Chromium's sandbox/process model and isolate profile data.
5. Adapt Chromium browser services through explicit versioned APIs. Do not share cookies, passwords, profile directories or security principals across independent Chromium/QtWebEngine runtimes without an explicit reviewed design.
6. Use KUE for KDE integration, adaptive UX, capability discovery, diagnostics and conformance; use KWin/Wayland and Chromium Ozone through supported platform interfaces.
7. Qualify desktop, touch/adaptive, accessibility, IME, media, WebRTC, downloads, permissions, certificates, printing/PDF, GPU/software fallback, fractional scaling, HDR/color, multi-GPU and suspend/resume.
8. Promote the Qt-first frontend only after source, license, build, security, functional and board-specific qualification. Keep Ash compatibility selectable until equivalent behavior is verified.

## Explicit non-goals and safety gates

- Do not replace Blink, V8, Skia, cc, Viz or Chromium's browser security architecture with QML or a second web implementation.
- Do not route web-page rendering through Qt Quick scene-graph primitives as a substitute for Blink.
- Do not force Qt WebEngine's Chromium submodule to the ChromiumOS revision; choose a supported matched Qt WebEngine release or maintain a reviewed, reproducible port.
- Do not remove native kernel, drivers, firmware, DRM/KMS, Mesa, Ozone, board sysroots, Portage/eBuild, verified boot, recovery or update authorities.
- Do not enable remote debugging, unsandboxed execution, unreviewed third-party scripts, unverified binaries, device flashing, firmware mutation, production signing or enrollment.
- Source inspection and metadata validation do not constitute a successful Qt WebEngine build, ChromiumOS image build, browser launch, runtime integration or board qualification.

## References

- [Blink project](https://www.chromium.org/blink/)
- [Qt WebEngine rendering documentation](https://wiki.qt.io/QtWebEngine/Rendering)
- [Canonical Qt WebEngine source](https://github.com/qt/qtwebengine)
- [Stage3 Qt WebEngine fork](https://github.com/Interested-Deving-1896/qtwebengine)
- [Stage3 Qt/QML/KDE downstream architecture](chromiumos-qt-qml-kde-downstream.md)
- [KDE Union graphics/input/Ozone contract](kde-union-engine-chromium-graphics-input.md)
- [KDE Union Browser contract](kde-union-browser-falkon-angelfish.md)
