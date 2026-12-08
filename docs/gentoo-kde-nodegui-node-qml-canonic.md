# Gentoo KDE, NodeGui and Node/QML integration

## Purpose

This integration maps the Gentoo KDE packaging ecosystem and the supplied Node.js/Qt/QML projects into the ChromiumOS-stage3 Qt 6 / QML / KDE Plasma 6 downstream. These are complementary sources and application integration options, not interchangeable desktop implementations.

## 1. Gentoo KDE packaging lineage

Canonical references:

- Gentoo KDE guidance: https://wiki.gentoo.org/wiki/KDE
- KDE team's testing overlay: https://github.com/gentoo/kde
- Official overlay infrastructure: https://gitweb.gentoo.org/proj/kde.git
- Stage3-owned mirror: https://github.com/Interested-Deving-1896/kde-gentoo-overlay-mirror

The Gentoo KDE wiki is a packaging and operational reference for Plasma, KDE Frameworks, KDE Gear, profiles, USE flags, graphics/Wayland prerequisites and package dependencies. The `gentoo/kde` repository describes itself as the KDE team's testing overlay for experimental, pre-release and live KDE packages; it is not the canonical Gentoo main repository. The official Gentoo overlay infrastructure is the authority for that overlay. The Interested-Deving mirror is a replica/cache and must be checked against the official source before use.

Stage3 should use these sources to:

- derive Qt 6 / KF6 / Plasma 6 package dependency and feature profiles;
- learn ebuild conventions, USE-flag semantics, slot/subslot and ABI constraints;
- build an explicit package allowlist and stable/testing/live promotion policy;
- compare package versions and patches against KDE Neon and upstream KDE release sources;
- identify required graphics, DRM, Mesa, Wayland, input, audio, accessibility and session components.

Do not blindly import the KDE testing overlay into ChromiumOS. ChromiumOS's ebuild/eclass, board sysroot, toolchain, package masks, USE flags, init/service model and image construction are not interchangeable with a general Gentoo installation. Every ebuild or patch must be reviewed and adapted to the exact ChromiumOS branch and board. The Gentoo overlay remains a packaging reference and optional source for individually qualified patches, not a replacement package manager or a new source authority.

Mirror policy: record canonical upstream remote, commit, fetch time, object identity and content digest. Verify mirror ancestry and divergence before syncing. Never push downstream changes to Gentoo upstream without separate authorization. Preserve license files, copyright notices and Gentoo/KDE contributor attribution.

## 2. NodeGui

Upstream: https://github.com/nodegui/nodegui  
Owned fork: https://github.com/Interested-Deving-1896/nodegui

NodeGui is a Node.js native desktop UI framework powered by Qt 6. It exposes native Qt widgets and event handling with CSS-like styling and supports Node.js modules. It can provide a supported JavaScript/TypeScript application-development path for selected Stage3 desktop tools.

Position it as an **optional application framework**, not the Stage3 shell or QML engine:

- Plasma/KDE and native Qt/QML remain the default desktop and declarative UI stack.
- NodeGui can host standalone native-widget applications where a Node.js ecosystem is materially useful.
- React NodeGui/Vue NodeGui/Svelte NodeGui are separate ecosystem integrations and must be individually assessed if later requested.
- NodeGui's widget model and CSS-like styling are not QML; avoid duplicating the same system UI in both frameworks.
- Package against Stage3's Qt 6 ABI and system libraries; do not bundle opaque or mismatched Qt runtimes.
- Build native components from reviewed source in the target sysroot. Audit npm dependency lockfiles, lifecycle scripts, native addons, licenses and provenance. No unreviewed npm install scripts or downloaded binary payloads are executed during discovery.

The owned fork currently has a generated README with incomplete architecture/description sections. Treat it as a fork candidate, not evidence of a complete downstream adaptation. Compare its commit ancestry and diff with nodegui upstream before accepting it.

## 3. Node.js ↔ QML interoperation

### Preferred current candidate: node-3d/qml

Upstream: https://github.com/node-3d/qml  
Owned fork: https://github.com/Interested-Deving-1896/qml

This project is an offscreen QML interoperation addon for Node.js, built for Qt 6.8.0 and using Node-API (N-API). Its `View` interface loads QML scenes and renders them to OpenGL textures, with event and property/method bridging. It is the most directly relevant of the supplied projects for experiments where a Node.js process needs to embed or control a QML view.

Qualification requirements:

- Pin and test the exact Qt 6 minor version, Node runtime, N-API level, compiler ABI, graphics stack and platform.
- Prefer reproducible source builds over upstream precompiled npm binaries.
- Verify release provenance/attestations and hashes before any binary is admitted; the upstream README documents GitHub artifact attestations, which must be independently checked.
- Validate OpenGL context ownership, Wayland integration, input routing, resize/lifecycle, thread affinity, crash isolation and headless operation.
- Keep QML engine initialization and plugin/library paths controlled; do not load arbitrary remote QML or plugins.
- Treat Node-to-QML property/method invocation as a typed, permission-limited IPC boundary, not a privilege escalation path.

Use it for a prototype and controlled application integration only after ABI and graphics qualification. It is not a replacement for Qt Quick, Plasma, or the native Stage3 shell.

### Historical research only: trollixx/node.qml

Upstream: https://github.com/trollixx/node.qml  
Owned fork: https://github.com/Interested-Deving-1896/node.qml

The project describes a Node.js compatibility layer for QML, but explicitly states that it is work-in-progress and not ready for practical use. Its documented requirements target a Qt 5.5 development snapshot plus a historical Qt patch. Node.js native C++ addons are outside its stated compatibility scope.

Keep this repository for historical research, API/architecture comparison and possible salvage of isolated ideas. Do not select it as a Stage3 runtime dependency, do not assume it works with Qt 6, and do not merge it into the modern `node-3d/qml` implementation. Preserve its LGPL-3.0 licensing and notices if code is ever reused.

## 4. Canonic QML browser

Upstream: https://github.com/canonic/canonic  
Owned fork: https://github.com/Interested-Deving-1896/canonic

Canonic is an experimental open-source browser implemented with Qt/QML and licensed GPL-3.0. It explores a browser-within-a-browser/QML content model. Its own security notes explicitly identify missing modern browser protections, including CORS enforcement, process separation, filesystem protection and permission controls; its safer demonstration path is WebAssembly.

Therefore:

- classify Canonic as a quarantined research/browser-prototype source;
- do not make it the default browser, browser engine, privileged web surface or ChromeOS browser-services replacement;
- do not load arbitrary websites or untrusted QML into a native Canonic process;
- preserve its GPL-3.0 obligations and assess all bundled dependencies/assets before reuse;
- investigate only in a disposable, network-restricted sandbox, preferably its WebAssembly mode;
- compare its QML rendering and composition ideas against Qt WebEngine and the existing Chromium browser security architecture.

Qt WebEngine remains the preferred embedded browser path, with its exact compatible Chromium snapshot and patchset. Canonic is not a substitute for Chromium's multi-process sandbox, network stack, origin model or browser security review. The upstream repository's last push metadata is older than the current project activity; check upstream maintenance status and fork divergence before investing in a port.

## 5. Combined target architecture

| Layer | Primary authority / choice | Role of supplied projects |
|---|---|---|
| Desktop session and shell | KDE Plasma 6 | Gentoo KDE guides package composition; none of the Node projects replaces Plasma |
| Qt libraries and KDE apps | Qt 6 / KDE Frameworks 6 / KDE Gear | Gentoo ebuilds provide packaging/dependency reference |
| Native declarative UI | QML / Qt Quick / Kirigami | `node-3d/qml` may bridge Node applications to QML |
| Optional JS native-widget apps | Node.js + NodeGui | Standalone app framework, not the system shell |
| Legacy Node/QML research | trollixx/node.qml | Quarantined Qt 5-era research only |
| Browser embedding | Qt WebEngine | Canonic remains isolated browser research only |
| Package build and image | ChromiumOS native ebuild/board pipeline | Gentoo overlay is a reference; each package requires target-specific adaptation |
| Source/artifact provenance | BDFS | Store verified source snapshots, build inputs, SBOMs and qualified artifacts |

## 6. Phased implementation

1. **Read-only source audit:** resolve canonical remotes, default branches, immutable commits, fork ancestry/divergence, tags/releases, license files, submodules, workflows, dependencies and security advisories.
2. **Gentoo packaging map:** inventory Qt 6, KF6, Plasma 6 and KDE Gear ebuilds; compare them with ChromiumOS package/eclass support and the KDE Neon reference.
3. **Node framework qualification:** build NodeGui and node-3d/qml from source in isolated Qt 6 / Stage3-compatible environments; generate ABI and dependency matrices.
4. **Research quarantine:** record node.qml's historical Qt 5 constraints and Canonic's explicit browser security gaps; no production runtime wiring.
5. **Minimal prototypes:** create an unprivileged NodeGui sample app and a separate Node-API-to-QML offscreen sample; do not merge them into the desktop shell.
6. **Board qualification:** compile and test only through ChromiumOS-native board sysroots and build orchestration; qualify Wayland/DRM/GPU/input/audio and package lifecycle.
7. **BDFS publication:** publish immutable source locks, license/SBOM data, build attestations and artifacts only after validation.

## 7. Safety and status

Source discovery is read-only. Do not execute third-party hooks, npm lifecycle scripts, ebuild phases, browser content or downloaded binaries as part of inventory. No device installation, firmware change, verified-boot signing, enrollment or production activation is authorized by this integration.

This document records the intended architecture and a source-informed classification. It does not claim that these projects have been fully cloned, built, security-audited, packaged or integrated into a working ChromiumOS image.
