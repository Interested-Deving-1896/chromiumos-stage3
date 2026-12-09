# NodeOS and Aurora integration boundary

## Decision

Assimilate the two repositories as a **reviewed, optional userspace and historical-UI integration domain**, not as an alternative ChromiumOS platform foundation.

- Canonical NodeOS is a lightweight Linux-based operating system whose userspace, init layers and package model are built around Node.js and npm.
- `aurora-NodeOS` is a historical graphical interface for NodeOS based on ChromiumOS Ash and Aura. Its sampled history is identical to the canonical `joshgarde/aurora` history; it is not an independently maintained modern ChromiumOS shell.
- ChromiumOS remains the Stage3 platform authority. The Stage3 product UI remains Qt 6/QML/KDE Plasma 6/KDE Union by default. Blink/V8/Skia/cc/Viz and Chromium's GN/Ninja/depot_tools/DEPS remain authoritative for the browser.
- NodeOS is a research/reference source for evaluating isolated Node.js userspace services, package workflows and single-purpose workloads. It does not replace ChromiumOS init, system services, Portage/eBuild, kernel, drivers, board sysroots, boot, verified boot, image/update/recovery or security boundaries.
- Aurora is a historical architecture and UX reference for the former Ash/Aura desktop model and its dependency relationship to NodeOS. It does not become the Stage3 desktop, compositor, window manager, browser engine or current Ash implementation.

## Read-only audit snapshot

Observed 2026-12-08/09 through GitHub repository metadata, README, package metadata and selected license files:

| Repository | Observed revision | Role and disposition |
|---|---|---|
| `NodeOS/NodeOS` | `43f3ddb6153f24ffaa3b1e23abe3cf662624eb2f` | Node.js/npm-based Linux userspace OS; reference-only pending modern toolchain, kernel, dependency, security and reproducible-build audit |
| `Interested-Deving-1896/aurora-NodeOS` | `3afc1c70facbf78030e58ce543c93131d979a7b8` | Historical Ash/Aura-derived NodeOS GUI; reference-only |
| `joshgarde/aurora` | `3afc1c70facbf78030e58ce543c93131d979a7b8` | Canonical Aurora project named by the fork README; sampled fork tip is identical to this upstream tip |

The NodeOS README describes three boot layers (barebones, initramfs and usersfs), Node.js as userspace, npm-managed packages, and optional Docker/Vagga usage. Its package metadata reports version `1.0.0-RC3`, with old NodeOS-specific build dependencies and lifecycle scripts. The latest sampled upstream commit is from 2018. This is a valuable architectural reference but is not evidence of current toolchain compatibility, maintained dependencies, supported hardware or a production-ready ChromiumOS integration.

The Aurora README describes a GUI for NodeOS based on Ash and Aura. The owned fork's sampled master revision is the same commit as `joshgarde/aurora` master (zero ahead/behind in the sampled comparison). The README points its license references to the canonical `joshgarde/aurora` repository. The fork contains an MIT license for Aurora modifications and separate Chromium and ChromiumOS BSD-style license notices. This is a preliminary license inventory, not a complete per-file or third-party license audit.

## Integration model

### NodeOS

Permitted evaluation targets, after source and dependency qualification:

- A separate, unprivileged Node.js service or single-purpose workload running in an explicitly sandboxed userspace/container/VM profile.
- API-facing adapters that communicate with Stage3 through versioned, authenticated, least-privilege interfaces (for example D-Bus or a documented local service API).
- npm package metadata and build practices as research input only; each dependency must be pinned, provenance-checked, license-reviewed and assessed for lifecycle-script and supply-chain risk.

NodeOS's historical barebones kernel, initramfs, usersfs, PID 1, account/permission model, package installation and boot scripts are **not** imported into the ChromiumOS host. Do not run npm lifecycle scripts, install NodeOS packages, boot supplied images, or grant host/device access during discovery.

### Aurora

Use Aurora only to inform a historical compatibility analysis of Ash/Aura UI responsibilities and the old NodeOS desktop integration. Where useful, map concepts to current Stage3 abstractions:

- Qt Quick/QML/KDE Union owns the default Stage3 product UI.
- Plasma/KWin owns the Plasma session compositor and window management.
- Chromium Ash remains a separately selectable compatibility shell only where the current Chromium source graph and board profile still support it.
- Aura concepts are evaluated against current Chromium APIs; historical Chromium source, old dependencies and old UI code are not presumed portable.
- Browser content continues to use Chromium's Blink/V8/Skia/cc/Viz stack, not Aurora.

No Ash/Aura source is merged into the Qt/QML frontend merely because Aurora was built on those components. Any future port must be a separately scoped, reviewed UI adapter with exact Chromium revision compatibility and security review.

## Source, license and security gates

Before any executable adoption:

1. Resolve complete immutable source trees and submodules/dependencies for both NodeOS and Aurora.
2. Reconcile fork ancestry and identify any fork-only changes; do not treat the matching Aurora tip as proof that every file is audited.
3. Audit all licenses, copyright notices, Chromium/ChromiumOS third-party notices, npm dependency licenses and generated/bundled assets.
4. Replace floating npm/Git dependencies with a lockfile and immutable source/artifact hashes; audit package lifecycle scripts and transitive dependencies.
5. Establish supported Node.js versions, compiler/toolchain, libc/sysroot, kernel ABI, CPU architectures and reproducible build recipes.
6. Define a sandbox profile with no ambient root, raw-device, host-filesystem, network or secret access; grant capabilities individually and test escape boundaries.
7. Run dependency, static, unit, integration and vulnerability tests before any target-board qualification.

## Stage3 authority and fail-closed defaults

- ChromiumOS manifest, board configuration, Portage/eBuild, kernel, drivers, firmware, boot, verified boot, image, update and recovery remain authoritative.
- Qt 6/QML/KDE Plasma 6/KDE Union remains the default Stage3 product UI.
- Chromium's selected source manifest and DEPS graph remain authoritative for browser source and V8.
- No automatic clone, npm install, lifecycle-script execution, build, boot, package install, runtime launch, host integration or network permission is enabled by this contract.
- No device mutation, firmware flashing, verified-boot signing, enrollment or production release is authorized.
- Unqualified components remain quarantined or reference-only.

## Qualification still required

This integration contract and validator are inventory/policy work only. They do not establish a successful NodeOS build, modern Node.js compatibility, a working Stage3 service, Aurora port, browser integration, ChromiumOS image, board boot or runtime security qualification.
