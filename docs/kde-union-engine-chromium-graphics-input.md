# KDE Union Engine: Chromium graphical stack and Plasma Nano-first migration

## Decision

ChromiumOS-stage3 adopts a KDE Union Engine (KUE) as the downstream integration and policy layer for Chromium's graphical stack. KDE Plasma is the default Stage3 shell/session family and KWin is the default Wayland compositor/window manager. Plasma Nano is the first qualification target; additional Plasma variants are enabled only after Nano's contracts and tests pass.

This is a downstream architecture decision. It does not describe upstream Google ChromeOS as KDE-based and does not imply that every Chromium subsystem is rewritten in QML.

## Ownership model

| Layer | Primary responsibility | KUE relationship |
|---|---|---|
| Plasma variants | Desktop shell, panels, settings, session UX | Consume KUE capabilities and QML/Kirigami UI |
| KWin | Wayland compositor, window policy, display scheduling and protocol implementation | Owns the desktop compositor lifecycle; KUE integrates through supported Wayland/KWin interfaces |
| KDE Union Engine | Downstream capability registry, adapters, policy, lifecycle coordination, diagnostics and conformance tests | Unifies contracts; does not become a competing compositor or duplicate privileged input stack |
| Chromium Ozone | Platform abstraction for Chromium window-system, input and graphics integration | Keep upstream Ozone interfaces; select and qualify Wayland or DRM/GBM/headless backends |
| Aura/Ash | Chromium UI/windowing framework and ChromeOS shell capabilities | Extract capability contracts and adapt selected shell features to KDE; retain Ash compatibility mode during migration |
| MUS/Mash | Historical service/process separation experiments | Architectural reference only; do not revive obsolete runtime flags or assume current support |
| Pychrome | Small PyQt5 + Qt WebEngine browser-window prototype | Quarantined UX reference; not a browser engine or shell |
| Native platform | Linux kernel, HID, evdev, DRM/KMS, Mesa, firmware, board sysroots and verified boot | Remains authoritative; KUE consumes documented interfaces and never replaces security-critical foundations |

KWin is the window manager/compositor. Plasma is the desktop shell. KUE is the integration engine between the product's policy/services and those KDE components. They must not compete for display, input, session or compositor ownership.

## Input architecture

The ChromiumOS input path begins with device transports (USB, I2C, Bluetooth and platform keyboard interfaces), kernel HID/device drivers and kernel event APIs such as evdev and joydev. ChromeOS then has Ozone evdev converters and the Gestures library for touchpad/mouse gesture interpretation. Touchscreen, tablet/stylus and keyboard paths are distinct.

For Stage3:
- Keep kernel drivers, HID, evdev, uinput and device permissions in the native OS.
- KWin/Wayland owns compositor-facing seat, pointer, keyboard, touch and tablet routing for the desktop session.
- Use libinput/Wayland protocol handling where supported by the selected KWin stack; do not feed the same physical device independently into KWin and an Ash/Ozone evdev owner.
- Chromium running as a Wayland client receives input through Ozone/Wayland and the compositor protocol, rather than directly owning the desktop's raw evdev devices.
- Preserve ChromeOS-specific gesture algorithms or device quirks as isolated, tested adapters only where needed; avoid duplicating libinput/KWin gesture processing.
- Model keyboard layouts, IME/input methods, accessibility, stylus buttons, palm rejection, touchpad gestures, gamepads, hotplug, suspend/resume and multi-seat as explicit capabilities.
- Raw input capture and event logs can contain sensitive keystrokes and pointer activity. Diagnostics must be opt-in, redacted, access-controlled and short-lived.

## Graphics and rendering architecture

Chromium's graphics stack includes Blink painting, Skia, cc compositor/raster scheduling, Viz/display compositing, GPU process and GPU command interfaces, ANGLE and platform-specific graphics buffers/synchronization. It is not interchangeable with Qt Quick's scene graph.

KUE defines an integration boundary, not a wholesale renderer replacement:
- Chromium browser chrome/system-facing UI is progressively rebuilt in Qt 6/QML/Kirigami where practical.
- Web content continues through Blink, Skia, cc, Viz and the sandboxed renderer/GPU architecture.
- KWin is the Wayland compositor and final desktop composition owner.
- Qt Quick uses its own scene graph/rendering pipeline, coordinated with KWin through supported Wayland/EGL/GBM/DRM interfaces.
- Shared GPU buffers, explicit synchronization, color spaces, HDR, fractional scaling, overlays, video decode, zero-copy and multi-GPU paths require ABI/protocol and hardware qualification; never assume a texture can be passed safely between independent graphics stacks.
- Preserve GPU process isolation and crash recovery. Software rendering remains a tested fallback when acceleration is unavailable or blocklisted.

The desired end state is a Qt/QML/KDE browser UI around Chromium's secure web platform and rendering engine, not replacement of Blink or Skia with QML.

## Ozone and Wayland

Ozone is Chromium's platform abstraction below Aura for low-level input and graphics. Current Chromium source documents distinct headless, DRM/GBM, Wayland and X11 platforms. Wayland is an actively developed upstream backend; the old xingri/ozone-wayland-webOS repository is a historical external Ozone implementation with old GYP-era build instructions and pinned Chromium revisions.

The user-owned fork at https://github.com/Interested-Deving-1896/ozone-wayland-webOS is a downstream candidate for audit, not a presumed current backend. Before any code reuse:
1. Resolve exact fork parent, upstream ancestry, current HEAD, Chromium revision pin and patchset.
2. Compare against current in-tree Chromium Ozone/Wayland and identify code already upstreamed, obsolete GYP/GN interfaces and unmaintained patches.
3. Verify license and all notices at the exact pinned commits.
4. Prefer upstream Ozone/Wayland. Port only still-missing, independently valuable webOS-specific functionality into a narrowly scoped adapter or maintained patch series.
5. Keep webOS-specific protocol/display assumptions out of the generic Plasma/KWin path unless they are demonstrably portable.

The old external implementation must not replace current Chromium Ozone/Wayland or be built using its obsolete instructions without a dedicated compatibility environment.

## Plasma Nano-first qualification

Plasma Nano is the first Stage3 graphical target and a headless-oriented integration baseline, not a claim that all desktop graphical workloads can be qualified without a display server.

Phase 0 — inventory and pin:
- Pin Chromium/ChromiumOS source revisions, Qt/KF/Plasma/KWin versions, kernel/DRM/Mesa stack and board/toolchain.
- Build capability matrix for headless, Wayland/KWin and DRM/GBM targets.
- Record upstream feature status and source/license provenance.

Phase 1 — Nano service foundation:
- Define KUE service APIs, D-Bus interfaces, lifecycle, permissions, configuration schema, health reporting and diagnostics.
- Validate boot-to-service, user/session boundaries, no-display startup, graceful shutdown, recovery and resource limits.
- Use headless Ozone and software rendering for deterministic browser/UI automation where supported.
- Keep device input, display modesetting, firmware and secure boot outside unprivileged QML services.

Phase 2 — browser UI:
- Map Chromium browser chrome surfaces (window frame, tabs, toolbar, menus, dialogs, downloads, permission prompts, settings, accessibility) to Qt/QML implementations.
- Keep Blink/web content, network stack, profile/security boundaries, sandboxing and GPU process intact.
- Define interoperability contracts for popups, drag/drop, clipboard, IME, accessibility, notifications, file chooser and external protocols.

Phase 3 — interactive Plasma Nano on KWin/Wayland:
- Validate native Wayland Ozone, KWin seat/input, HiDPI/fractional scale, multi-monitor, window restore, clipboard, IME, tablet/touch, pointer constraints and fullscreen.
- Validate graphics synchronization, GPU reset, software fallback, video, HDR/color management and power behavior.
- Keep Ash as an opt-in compatibility session until all required capabilities pass.

Phase 4 — variant promotion:
- Promote the same KUE APIs and test suite to each additional Plasma variant.
- Variant-specific shell UX may differ; service APIs, permissions, rendering/input contracts and browser security invariants remain stable.
- Require per-board/per-GPU/per-input qualification before marking a variant supported.

## Required tests and release gates

- Static contract/schema validation and source revision/license inventory.
- Unit and integration tests for KUE services and adapters.
- Headless Ozone browser tests, screenshot baselines and accessibility checks.
- Wayland/KWin interactive UI tests under controlled compositor sessions.
- Input conformance using synthetic uinput/evdev fixtures; never require real device writes in CI.
- Graphics tests for GPU and software fallback, Viz/Skia output, synchronization, color management, scaling, video and context loss.
- Browser security tests for sandboxing, site isolation, permission mediation, downloads, certificates and external protocol dispatch.
- Board qualification for each target's input, DRM/KMS, Mesa, firmware, suspend/resume and verified-boot integration.

No flashing, enrollment, production signing, firmware mutation, device recovery or release activation is authorized by these architecture contracts.

## References

- ChromiumOS input stack: https://www.chromium.org/chromium-os/developer-library/reference/infrastructure/input-stack/
- Chromium graphics overview: https://www.chromium.org/developers/design-documents/chromium-graphics/
- Chromium Ozone overview: https://chromium.googlesource.com/chromium/src/+/HEAD/docs/ozone_overview.md
- Historical external Ozone-Wayland/webOS: https://github.com/xingri/ozone-wayland-webOS
- Stage3 fork candidate: https://github.com/Interested-Deving-1896/ozone-wayland-webOS
- Chromium Wayland progress (Feb 2025): https://www.phoronix.com/news/Chromium-Ozone-Wayland-2025
- Chromium Wayland color management (Aug 2025): https://www.phoronix.com/news/Chrome-Lands-Wayland-CM

Phoronix articles are secondary reporting; current Chromium source, protocol specifications and KWin/Qt documentation are implementation authorities.

## Initial read-only audit: Stage3 Ozone-Wayland/webOS fork

The GitHub connector confirms that both `xingri/ozone-wayland-webOS` and `Interested-Deving-1896/ozone-wayland-webOS` expose the `webOS_3.0_base` default branch and the same reported repository size (2,252 KB). This metadata alone does not establish commit identity or ancestry.

The Stage3 fork's inspected README still describes Ubuntu 12.04, Wayland 1.4-era dependencies, GYP, `gclient`, external patch application, and a Chromium revision recorded in `.DEPS.git`. The referenced `.DEPS.git` file was not present at the inspected branch/path. The fork contains `ozone_impl.gyp` and `supplement.gypi`, confirming the legacy GYP build integration. Its LICENSE file contains the 2013 Intel BSD-style three-condition notice; preserve that notice and audit every source file's headers before any reuse.

Initial disposition: **historical/quarantined**. No clone, build, patch execution or runtime launch was performed. Next audit must compare exact Git object IDs and commit ancestry with xingri upstream, inspect all branch/tree contents and source headers, and compare the implementation with current Chromium Ozone/Wayland. Do not infer that the fork is a current webOS port merely from its repository name.
