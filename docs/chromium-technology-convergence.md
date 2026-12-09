# Chromium technology convergence: Chromium, Node.js and Electron

## Decision

Treat Chromium, Node.js and Electron as a coordinated but separately versioned technology family within ChromiumOS-stage3. The initiative is named **Chromium Technology Convergence**. It is an integration, modernization and source-governance programme—not a proposal to flatten the projects into one source tree or make them share one runtime binary.

The technical relationships matter:

- **Chromium** is the browser/platform project. Its selected `chromium/src` revision, `DEPS`, GN/Ninja graph and toolchain define the browser's Blink, V8, Skia, cc, Viz, GPU, sandbox and browser-process stack.
- **Node.js** is a standalone JavaScript runtime built on V8. It is not a Chromium distribution and is not itself based on the Chromium browser. Node.js has its own event loop and native runtime APIs (including libuv), module system, native addon ABI and build/release lifecycle. It may bundle a V8 revision independently from the Chromium browser.
- **Electron** is a desktop application framework built from Chromium plus Node.js, with an Electron-specific integration layer and release matrix. Its Chromium and Node.js versions are deliberately paired so their V8 interfaces are compatible. Electron is therefore Chromium-derived, but it is not a replacement for the ChromiumOS platform, native Qt/KDE shell or canonical Chromium browser.
- **V8 is shared technology, not a shared binary contract.** Chromium, Node.js and Electron may build different V8 revisions/configurations. Do not link a Node or Electron process against Chromium's internal V8 library or assume ABI compatibility.

## Stage3 target architecture

| Layer | Default authority | Convergence rule |
|---|---|---|
| OS and board | ChromiumOS manifest, board sysroots, kernel, drivers, firmware, boot, verified boot, update/recovery | Remains canonical; no NodeOS/Electron distro replaces it |
| Browser | Chromium source graph and matched Blink/V8/Skia/cc/Viz | One browser engine and browser security/process authority |
| Product UI | Qt 6, QML/Qt Quick, KDE Plasma 6, KDE Union | Native Stage3 shell, settings, launcher and management UI |
| JavaScript services | Separately built and pinned Node.js runtime | Unprivileged services/workloads behind versioned authenticated APIs |
| Desktop app compatibility | Optional Electron runtime | Selected applications only, isolated from OS control plane |
| Shared engine lineage | V8 source revisions recorded per consumer | Compatibility and security coordination, not forced binary sharing |
| Source and automation | FSA source/patch/CI/mirror engines | Deterministic intake, review, update and validation |
| Artifact/provenance plane | BDFS Blended Unified Namespace | Immutable source/artifact objects, SBOM/provenance and quarantine/qualification |

Qt/QML/KDE remains the default Stage3 product UI. Electron may be offered as an application compatibility runtime where a real app requires Electron APIs; it must not become the default desktop shell or duplicate the native Stage3 browser. Where a native Qt/QML implementation is practical, prefer the native frontend and keep any Node.js backend behind a stable service interface.

## Node.js integration

Use the canonical Node.js source and its own supported build configuration for standalone Node.js workloads. Pin the Node release, source commit, bundled V8 revision, libuv, OpenSSL and other third-party dependencies as one build provenance record. The Node.js build must not silently substitute Chromium's V8 or alter Chromium's DEPS graph.

Potential consumers include Node-based developer tools, selected system-independent services, build tooling and Qt/QML application adapters (for example NodeGui or Node↔QML bridges after separate review). A Node process is not a privileged system daemon by default. Service integrations require a dedicated account, restricted filesystem view, explicit network policy, resource limits and versioned authenticated IPC/API. No arbitrary npm package or lifecycle script is trusted merely because it is in a lockfile.

The owned `Interested-Deving-1896/node` README identifies it as a Node.js fork and describes Electron-specific Node branches; it also says its `master` branch is unused and documents historical Electron/Node/V8 combinations. Treat it as a source-history and patch-discovery input, not the current Node release authority. Reconcile it against canonical `nodejs/node` and current Electron-maintained Node branches before adopting any patch.

## Electron integration

Electron is an optional application runtime, not the Stage3 browser engine or desktop environment. A qualified Electron application must pin a specific Electron release whose bundled Chromium and Node versions are an explicitly compatible pair. Record the Electron release, Chromium revision, Node version/revision, V8 revision, build configuration, native modules/ABI, target architecture, patches, dependency lock, SBOM and artifact hashes.

Security defaults for Stage3 Electron apps:

- renderer sandbox enabled;
- `contextIsolation` enabled;
- `nodeIntegration` disabled in renderers;
- narrowly scoped, reviewed preload bridges;
- no remote code or unreviewed dynamic package installation;
- explicit navigation, permission, download, protocol and IPC allowlists;
- no direct access to Stage3 privileged APIs, raw devices, host secrets or BDFS write operations;
- application-specific profiles and data stores; no sharing Chromium browser cookies/passwords with Electron;
- timely Electron/Chromium/Node security updates, with a defined support window and emergency update path.

The owned Electron repository README describes Electron as a cross-platform desktop framework based on Node.js and Chromium. The owned `BrowserOS-Electron` discovery result identifies an abandoned Electron 9.4.4 / Chromium 83 prototype; keep it historical/reference-only. The owned ElectronOS repository describes a toy Linux emulator and is not an OS foundation. The old Chromium/Electron/NW.js/Node merge-migration monorepo is a migration reference only, not a new canonical source graph.

## FSA responsibilities

FSA is the source-intake, synchronization, patch and CI orchestration layer. It should expose separate provider-neutral engines with explicit origins and source authorities:

1. Discover canonical upstreams and owned mirrors/forks; retain repository identity, default branch, license evidence and immutable commit.
2. Compare owned forks against their actual upstreams; identify ahead/behind/diverged state and fork-only patches. Never overwrite fork-only work blindly.
3. Maintain distinct source locks for Chromium, Node.js and Electron. The Electron lock additionally binds its Chromium and Node versions and V8 compatibility tuple.
4. Generate reviewable update branches/PRs, patch queues and migration reports. No automatic merge or source promotion.
5. Run static metadata/schema checks, license/provenance/SBOM checks and project-native tests in isolated runners. Never run arbitrary npm lifecycle scripts during discovery.
6. Coordinate security update intake across the three release streams while preserving each upstream's supported release cadence.
7. Emit signed/attested build-intent and source-provenance descriptors for BDFS; FSA's successful sync or CI status is not itself a trust promotion.

FSA must not rewrite Chromium, Node and Electron into a monorepo, force one common release number, or conflate their package managers/build systems. Chromium remains GN/Ninja/depot_tools + `DEPS`; Node.js retains its supported upstream build graph; Electron retains its matched Chromium/Node integration and build system.

## BDFS responsibilities

BDFS is the shared Blended Unified Namespace and artifact/provenance authority—not a source control replacement or universal package manager.

- Store source snapshots and build outputs as immutable content-addressed objects with origin, commit, tree digest, acquisition evidence and license status.
- Keep Chromium, Node and Electron source locks distinct and link them through a typed compatibility manifest.
- Record SBOMs, dependency closure, compiler/sysroot, GN args or Node/Electron build configuration, patches, test evidence, security advisories and artifact hashes.
- Keep new/unreviewed sources and artifacts quarantined. FSA may submit descriptors; only BDFS policy can qualify them.
- Permit downstream consumption only after provenance, license, vulnerability, reproducibility and target compatibility gates pass.
- Never allow an npm package, Electron app, native addon or build artifact to gain host privileges from namespace presence or a valid digest alone.

## Upgrade and refactoring sequence

1. **Inventory and lock:** enumerate owned and canonical Chromium, Node.js and Electron sources, forks, release lines, dependencies and existing FSA/BDFS integrations.
2. **Ancestry and patch audit:** compare each owned fork with canonical upstream; preserve fork-only commits and separate historical branches.
3. **Compatibility matrix:** resolve supported Chromium↔V8, Node↔V8 and Electron↔Chromium↔Node tuples for each selected release; reject incompatible mixes.
4. **Supply-chain baseline:** licenses, SBOM, provenance, dependency lockfiles, lifecycle scripts, native addons, reproducible build inputs and security advisories.
5. **FSA automation:** source-lock generation, fork drift reports, controlled update PRs, patch queue validation and project-native CI.
6. **BDFS exchange:** immutable snapshots, typed compatibility records, artifact quarantine and qualification reports.
7. **Isolated build qualification:** build each project with its own upstream toolchain in unprivileged isolated runners; run upstream suites and Stage3 integration tests.
8. **Stage3 pilots:** first a non-privileged Node.js service and one low-risk Electron app; test API boundaries, sandbox, update/rollback, resource limits and accessibility.
9. **Promotion:** only after target-board validation and explicit review. Keep native Qt/QML/KDE UX and Chromium browser authority unchanged.

## Discovery snapshot and dispositions

The initial owner-scoped search and README inspection found these relevant owned repositories. This is a discovery inventory, not a full tree, ancestry, dependency or license audit.

| Owned repository | Observed role | Initial disposition |
|---|---|---|
| `Interested-Deving-1896/node` | Node.js source fork; README documents historical Electron Node branches and an unused master | Audit fork ancestry/branches; do not treat master as release source |
| `Interested-Deving-1896/nodejs` | Node.js-related repository; contents not yet audited | Quarantine pending identification |
| `Interested-Deving-1896/NodeOS` | Node.js/npm Linux userspace OS reference | Reference-only under the NodeOS contract |
| `Interested-Deving-1896/nodegui` | Node.js Qt native-widget framework fork | Optional Qt app adapter; README currently incomplete |
| `Interested-Deving-1896/setup-node` | GitHub Actions Node.js setup action fork | CI tooling candidate; audit upstream drift and action pinning |
| `Interested-Deving-1896/node-build` | Node.js version build/install tooling fork | Developer tooling candidate; never use floating downloads in production |
| `Interested-Deving-1896/electron` | Electron source fork; README describes Chromium + Node desktop framework | Audit upstream ancestry, release branch, patches and build dependencies |
| `Interested-Deving-1896/ElectronOS` | Toy Linux emulator described as JavaScript project | Reference-only; not ChromiumOS or a system base |
| `Interested-Deving-1896/BrowserOS-Electron` | Electron-based browser/OS prototype; README identifies Electron 9.4.4 / Chromium 83 and says likely unmaintained | Historical/reference-only |
| `Interested-Deving-1896/merge-migration-monorepo-chromium-electron-nwjs-node` | WIP tree/overlay migration notes | Reference-only; not a canonical combined source tree |
| `Interested-Deving-1896/electron-builder` | Electron packaging tool fork | Optional packaging adapter after provenance/license/build audit |
| `Interested-Deving-1896/electron-updater` ecosystem repositories | Electron update tooling and examples | Optional app-level updater candidates; never replace ChromiumOS system updater |

The owner search also surfaced other Node and Electron projects. They must be added only after their actual purpose and provenance are verified; name matches alone do not establish suitability.

## Fail-closed defaults and explicit non-goals

This contract does not authorize bulk source cloning, npm/pnpm/yarn installation, lifecycle scripts, package execution, Electron app launch, production builds, privileged services, device mutation, firmware flashing, verified-boot signing, enrollment or release publication. No project is runtime-qualified by this document. No source was rewritten or merged. The existing ChromiumOS and BDFS authorities remain intact.

## Qualification still required

Complete upstream/fork tree and submodule comparison; immutable source SHAs; per-file and transitive license audit; Node/Electron release and ABI compatibility; native addon review; npm lifecycle and package provenance review; SBOM and vulnerability evidence; reproducible builds; Electron renderer/IPC sandbox tests; Node service confinement tests; BDFS namespace exchange integration; FSA update/patch/CI engine integration; and actual ChromiumOS target-board qualification.
