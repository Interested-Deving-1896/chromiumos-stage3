# Nodeium: optional ChromiumOS-stage3 product codename

## Status

Proposal only. `Nodeium` is an optional working codename for a future ChromiumOS-stage3 product edition/profile that demonstrates carefully selected NodeOS capabilities alongside the ChromiumOS platform. It is not an upstream project name, a distribution rename, a new operating-system implementation, or an approved public brand.

## Naming

The playful blend is:

- **Chromium + Node**: the technical relationship being explored.
- **Nodeium**: the concise optional codename.
- **NodeiumOS**: a possible informal name for a future edition/profile, only if the project later chooses to adopt it.
- **Chromiumium**: a deliberately playful mash-up, suitable for conversation, not recommended for technical identifiers.

Recommended wording while this remains experimental: **ChromiumOS-stage3 — Nodeium profile**.

Keep repository names, package identifiers, source manifests, boot labels, signing identities, update channels, firmware identifiers and compatibility claims under their existing authoritative names. Do not rename ChromiumOS or NodeOS components based on this proposal.

## Technical meaning

Nodeium would describe a product composition/profile, not a merger of operating-system internals:

1. ChromiumOS remains the operating-system foundation and retains its kernel, board support, drivers, init/service model, verified boot, image/update/recovery and security boundaries.
2. Chromium remains the browser platform: Blink owns web standards and document rendering; V8 owns JavaScript and WebAssembly execution; Chromium's Skia/cc/Viz stack owns web-content rendering and compositing.
3. Qt 6/QML/Qt Quick and KDE Plasma/KDE Union remain the default Stage3 product-interface direction. Plasma/KWin remains desktop compositor and window-management authority.
4. NodeOS is a reference for selected Node.js userspace patterns and may become a separately qualified, unprivileged workload or service profile. It does not replace ChromiumOS init, system services, package management, browser runtime or platform security architecture.
5. Any Node.js service integration must use versioned, authenticated, least-privilege interfaces and an explicit sandbox. No ambient root, host filesystem, raw-device, secret or network access is implied.

## Non-goals and safety

This proposal does not authorize:

- replacing ChromiumOS with NodeOS or merging their boot/system layers;
- replacing Blink, V8, Chromium rendering/compositing or Chromium's browser security model;
- replacing the Qt/QML/KDE product UI with Aurora/Ash;
- automatically cloning, installing, building, booting or executing NodeOS/npm content;
- enabling npm lifecycle scripts, host filesystem/network access or privileged capabilities;
- changing device state, firmware, verified-boot keys/signatures, partitions, update channels or production release identity.

All such activities remain disabled until separately reviewed, explicitly authorized where necessary, and qualified with reproducible builds, security and licensing evidence, and target-board tests.

## Adoption gates

Before using Nodeium as a public edition name or technical identifier:

- complete NodeOS source, dependency, provenance, lifecycle-script, license and security audits;
- define and test the Node.js runtime version, ABI, libc/sysroot, architecture and kernel compatibility;
- specify and test the sandbox and capability policy;
- define the product scope and support/maintenance ownership;
- review naming, trademark and repository/package namespace conflicts;
- obtain explicit product naming approval.

Until those gates pass, treat **Nodeium** strictly as an informal, optional codename for the experimental integration profile.
