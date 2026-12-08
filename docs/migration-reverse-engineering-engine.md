# Migration & Reverse Engineering Engine

## Purpose

The **Migration & Reverse Engineering Engine (MREE)** is the foundational analysis and transformation coordinator for ChromiumOS-stage3. It imports the canonical Chromium Browser and ChromiumOS source trees as immutable, provenance-tracked inputs; builds evidence-backed maps of their modules, APIs, dependencies, build targets and security boundaries; and prepares reviewable Qt 6/KDE 6 adapters and migration patches.

It establishes three composable product profiles:

1. **Frontend** — Qt 6/KDE 6 application and developer-interface layer.
2. **Backend** — Chromium and ChromiumOS native services, exposed through narrow, typed Qt-facing adapters.
3. **Headless** — Chromium headless/CDP automation and service workflows, orchestrated through isolated Qt 6 tooling where useful.

The goal is not a blind conversion of millions of lines of Chromium code into Qt. Chromium's renderer, content, network, GPU, multiprocess and security architecture, and ChromiumOS's platform, boot and update machinery remain authoritative. MREE discovers where Qt/KDE can replace or wrap an application-facing layer, where adapters can expose native services, and where native components must remain untouched.

## Canonical inputs

| Source | Canonical entry point | Acquisition model |
|---|---|---|
| Chromium Browser | https://chromium.googlesource.com/chromium/src | depot_tools, gclient, immutable Chromium revision, complete DEPS/toolchain lock |
| ChromiumOS | https://chromium.googlesource.com/chromiumos/manifest | repo manifest, immutable manifest revision and every project/toolchain/board dependency |

GitHub mirrors and owned forks are discovery and comparison surfaces, not source authority. A moving ref such as main, master or lkgr must be resolved to an immutable commit before it can become a reproducible input.

## Staged engine pipeline

1. **Acquire and attest** — record origin, commit, manifest/DEPS graph, license notices, hashes and provenance.
2. **Reverse-engineer statically** — parse source/build metadata without running upstream hooks; produce module, target, dependency, API/ABI and trust-boundary graphs.
3. **Classify semantics** — map capabilities to Qt/KDE adapter candidates, identify native-only components and publish gaps/risks with source evidence.
4. **Design adapters** — generate small, reviewable adapter skeletons, API contracts and fixture tests. No automatic whole-tree rewrite.
5. **Assemble profiles** — compose only qualified components into frontend, backend and headless profiles with explicit dependency locks.
6. **Qualify and promote** — isolated reproducible builds, compatibility/security tests, SBOM/license review, provenance attestation and human approval.

Each stage emits machine-readable artifacts and a report. Failed or unverified inputs remain quarantined; later stages cannot silently consume them.

## What Qt 6/KDE 6 means in each profile

### Frontend

Qt 6, KDE Frameworks 6 and Plasma 6 provide the native desktop shell, application navigation, settings, accessibility, developer control-plane and desktop integration. Qt WebEngine is the preferred Qt browser-engine integration where its Chromium snapshot and patch set match exactly. KIO, KConfig, Kirigami and other KDE facilities are optional adapters selected per capability.

This frontend is initially a host/developer environment and an application layer. It does not replace ChromiumOS Ash/Chrome or claim to be the ChromiumOS system UI.

### Backend

The backend is a **hybrid native-service architecture**, not a wholesale Qt rewrite. Chromium's content, Blink, V8, network, GPU, sandbox and multiprocess services remain Chromium-native. ChromiumOS platform services, board configuration, boot, recovery, verified boot and update mechanisms remain ChromiumOS-native. Qt-facing adapters expose narrowly scoped, versioned interfaces without bypassing native authorization or lifecycle rules.

CMake is appropriate for Qt/KDE adapter projects; it is not a replacement for Chromium GN/Ninja, depot_tools/DEPS, or ChromiumOS repo/Portage build workflows.

### Headless

Headless uses the unified Chromium headless implementation and CDP. Qt 6 may orchestrate test suites, job configuration and result presentation, but the browser remains a pinned Chromium artifact. Runtime requires an unprivileged isolated runner, Chromium sandbox, loopback-only CDP, ephemeral profiles, egress restrictions, resource/time limits and process cleanup.

## Initial integration points

- Chromium Browser Git-Source-to-Qt and ChromiumOS Git-Source-to-Qt.
- Chromium Browser Git-Source-to-KDE and ChromiumOS Git-Source-to-KDE.
- The existing headless Chromium automation contract.
- Qt WebEngine as the primary Qt browser-engine path; QtCef and QmlWeb remain separate, quarantined technology references and are not interchangeable engines.

MREE is the coordinator and evidence pipeline. It does not subsume the specialized source, browser, KDE, headless, KPort or BDFS contracts.

## Safety and promotion gates

- Source analysis is read-only. No third-party hooks, build scripts or generated executables run during discovery.
- All source revisions and transitive dependencies are immutable and recorded.
- Generated changes are patch artifacts for review, not auto-applied source rewrites.
- Every migration mapping requires evidence, license review and explicit native/adapter ownership.
- No automatic build, install, device mutation, firmware/partition write, vboot signing, enrollment or production release is enabled.
- Promotion requires isolated reproducible builds, tests, SBOM/license and security review, provenance evidence and human approval.

## Current implementation status

This increment adds the MREE architecture contract, consumer links, offline validator and fixture tests to PR #3. It does not claim to have cloned either full source tree, completed reverse engineering, generated production adapters, or built a Qt-based Chromium/ChromiumOS distribution. Those are subsequent stages gated by the pipeline above.
