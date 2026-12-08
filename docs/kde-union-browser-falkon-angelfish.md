# KDE Union Browser: Falkon, Angelfish and Plasma Browser Integration

## Decision

ChromiumOS-stage3 adopts a **KDE Union Browser (KUB)** capability model under the wider KDE Union Engine (KUE). KUB presents one coherent browser environment across Chromium Browser and the Plasma desktop while retaining Falkon and Angelfish as independently maintained upstream applications and preserving Chromium as the primary full-browser engine.

This is a downstream integration contract, not a claim that the three projects are one codebase or share one rendering engine.

## Roles and boundaries

| Project | Upstream role | Stage3 disposition |
|---|---|---|
| Chromium Browser | Full-featured browser with Blink/Skia/Viz, sandboxed renderer/GPU processes, extensions and mature web compatibility | Primary desktop browser and primary web-platform/security baseline |
| Falkon | KDE desktop browser using QtWebEngine; Qt Widgets-oriented browser chrome, plugins and KDE integrations | Desktop UX and feature reference; optional standalone browser and candidate source of reusable, license-compatible components |
| Angelfish | Kirigami/Qt Quick browser designed for small mobile devices and Plasma workspace integration; QtWebEngine Quick | Adaptive/mobile UX reference and optional compact-device browser; candidate reusable QML patterns |
| Plasma Browser Integration (PBI) | Browser-to-Plasma integration, native messaging host/extension and desktop services | Shared Plasma integration provider for supported Chromium-family browsers; avoid separate competing implementations |
| KDE Union Browser (KUB) | Stage3 product-level browser capability and UX contract | Shared settings, commands, capability discovery, adaptive navigation model, appearance, desktop integration and conformance tests |
| KDE Union Engine (KUE) | Wider platform integration/policy engine | Owns cross-component contracts and lifecycle coordination; does not become a browser engine or compositor |

Falkon currently identifies QtWebEngine as its rendering engine. Angelfish describes itself as a browser for small mobile devices and Plasma integration and uses QtWebEngine Quick. Both are valuable QtWebEngine references, but neither replaces Chromium's native browser stack.

## Unified product model

KUB is a shared UX and integration specification with device-adaptive frontends, not necessarily a single executable:

- **Desktop profile:** Chromium is the default full browser. Falkon remains an optional KDE browser and a reference for desktop navigation, bookmarks, downloads, history, permissions, tab handling and KDE service integration.
- **Compact/touch profile:** Angelfish contributes Kirigami/Qt Quick adaptive patterns: compact navigation, bottom controls, touch gestures, tab switching, mobile-site presentation and responsive layouts. These patterns may be implemented in Chromium's Qt/QML chrome without embedding Angelfish's webview.
- **Shared capability layer:** define stable contracts for tabs, navigation, history, bookmarks, downloads, permissions, profiles, search providers, external protocol handling, share/purpose actions, password storage, spellcheck, accessibility, session restore and browser-to-desktop integration.
- **Shared visual system:** align typography, icons, spacing, color scheme, dark/light/high-contrast behavior, focus, keyboard shortcuts and responsive breakpoints with KDE/Plasma conventions.
- **Engine separation:** Chromium content remains Blink/Skia/Viz and Chromium's renderer/GPU process architecture. Falkon and Angelfish remain QtWebEngine applications. Do not pass cookies, passwords, profile databases, arbitrary renderer objects or privileged IPC between engines as a shortcut to apparent unification.

## Integration with Chromium Browser

The target Chromium browser shell is Qt 6/QML/Kirigami where practical, with Chromium's native browser and web-content security architecture preserved. KUB contracts should first be implemented as browser-side adapters with explicit ownership and tests.

Recommended mapping:

- Chromium tab model and navigation controller remain authoritative for Chromium tabs and navigation.
- KUB provides a normalized UX/capability vocabulary; it must not maintain a second divergent source of truth.
- Use Chromium's existing profile, permission, download, history and password services rather than duplicating sensitive stores in a KDE daemon.
- Use supported KDE APIs (KWallet, KIO, Purpose/KDE Connect, notifications, file dialogs and portal interfaces) through narrow adapters and least-privilege permissions.
- PBI's supported browser extension/native-messaging path is the preferred reference for browser-to-Plasma communication. Audit protocol schemas, origins, message size, authorization, package ownership and lifecycle before enabling capabilities.
- PBI's extension is not automatically assumed compatible with every Chromium derivative or profile packaging format. Verify supported browser IDs, extension manifest, native-host registration and distribution packaging.
- Avoid exposing arbitrary command execution, unrestricted filesystem access, profile secrets, or untrusted page content to the native messaging host.
- Any Chromium UI replacement must preserve accessibility tree semantics, keyboard navigation, IME, focus, text selection, downloads, permission prompts, crash handling and security indicators.

## Integration with ChromiumOS Stage3 and Plasma

- Plasma is the default desktop shell; KWin remains the sole Wayland compositor/window manager.
- KUB integrates with Plasma through PBI and supported KDE services; it does not own compositor input, display or session lifecycle.
- Chromium uses the selected Chromium Ozone backend (Wayland preferred for Plasma) as a Wayland client.
- Plasma Nano is the first qualification target. Desktop, tablet and phone-like layouts are separate profiles over shared capability contracts.
- Keep the browser package, extension/native host, desktop service and QML UI independently versioned and testable.
- Preserve the ability to run Falkon and Angelfish standalone during migration and regression comparison.

## Upstream and fork audit (read-only snapshot)

Repository metadata and selected source files were inspected through the GitHub connector on 2026-12-08. This is a bounded audit, not a complete tree/license/ancestry audit.

### Falkon

- Canonical: https://github.com/KDE/falkon ; default branch `master`.
- User fork: https://github.com/Interested-Deving-1896/falkon ; default branch `master`.
- Both inspected README files have identical blob SHA `8ee5a768e6ba6c69df471d0da55908f5ccba504e`.
- Canonical inspected CMakeLists blob: `213c771da8743bce89450a234339fc49b401d000`; fork: `e62ccbe2e2338e02b75749640e5f84a2f65bd72a`. They differ. Canonical CMake metadata reports Gear 27.03.70; fork reports 26.03.71. Canonical build declares Qt 6.4 minimum and QtWebEngine Widgets; both include Qt Widgets and QtWebEngine.
- Latest sampled canonical commit: `e069b5d2ff092385995cecefbd7db47798193692` (2026-12-07); sampled fork commit: `da395062d90bfbf63da56ce883f42d5e5988b17a` (2026-02-26). GitHub's compare endpoint, using these sampled commits, reports the fork tip as the merge base and the canonical sample 169 commits ahead (fork ahead by 0). This establishes the sampled fork tip as an ancestor of that canonical sample; a full current tree/license audit is still required.
- Root `LICENSE` was not found at the inspected path; audit SPDX headers and actual licensing files before copying any code.

### Angelfish

- Canonical: https://github.com/KDE/angelfish ; user fork: https://github.com/Interested-Deving-1896/angelfish ; both default branch `master`.
- Inspected README blob is identical in both: `2c0830c22943381144773c24a95141bca67086c2`.
- Canonical CMakeLists blob: `ef2ea48a06e606d353a1f463f41f9cb174a1906e`; fork: `eb83789b57b829d22ec7681c34f850eb3a614aac`. Canonical declares Qt 6.10, KF 6.26, Kirigami Addons 1.12, QtWebEngine Quick and C++20; fork declares Qt 6.4, KF 5.240, QCoro 0.7 and CMake 3.16. The fork's build metadata is materially older.
- Sampled canonical commit: `fc4c49622cb7c049755e70aa489911396d1949ca` (2026-12-07); sampled fork commit: `d3966b49bbae88f9c19d14bdad0841c00a8ba80d` (2026-02-27). GitHub's compare endpoint reports the fork tip as the merge base and the canonical sample 168 commits ahead (fork ahead by 0). This establishes the sampled fork tip as an ancestor of that canonical sample; a full current tree/license audit is still required.
- CMakeLists declares SPDX LGPL-2.0-or-later. Root `LICENSE` was not found at the inspected path; retain per-file SPDX notices and audit complete tree licensing.

### Plasma Browser Integration

- Canonical: https://github.com/KDE/plasma-browser-integration ; user fork: https://github.com/Interested-Deving-1896/plasma-browser-integration ; both default branch `master`.
- Inspected README blob is identical: `f7f49ae50f6dac74278b8505e105df04e0209dc5`.
- Canonical CMakeLists blob: `1d488cd7afe0d9a6779f8015b14c35e6e01bae3b`; fork: `48960184844b46c4cc56362387ce5b9b8507f481`. Canonical declares project version 6.8.80 and Plasma dependency 6.7.90; fork declares 6.3.80 and dependency 6.2.90. Both require Qt 6.6 and KDE Frameworks 6.8 at the inspected files.
- Sampled canonical commit: `9e6437225c94893814b905be5543d39af5f1f37d` (2026-12-08); sampled fork commit: `f07ab7c02ae73f2faa4cfba934e849f364ed1b84` (2025-04-26). The fork history includes a sampled commit adding Flatpak Chromium-variant handling. GitHub's compare endpoint reports the fork tip as the merge base and the canonical sample 260 commits ahead (fork ahead by 0), so that change must not be presumed fork-only; verify its presence in the current canonical tree before treating it as downstream work.
- Exact branch ancestry, full extension/native-host protocol differences, packaging, all source headers and security review remain open.

## Fork maintenance policy

1. Canonical KDE Invent/GitHub repositories are upstream authorities. The user forks are downstream workspaces, not assumed current mirrors.
2. Fetch and pin exact upstream and fork commits, determine merge bases, compute complete tree diffs, inspect tags/submodules and classify downstream-only patches.
3. Rebase or port only reviewed changes onto current upstream. Do not overwrite useful fork-only work.
4. Preserve SPDX and third-party notices. No code is copied into Stage3 until file-level license provenance is recorded.
5. Avoid automated pushes to KDE upstream. Downstream fork updates and Stage3 pull requests are separate from upstream contribution.

## Phased implementation and acceptance

**Phase 0 — complete source audit:** full histories, trees, licenses, dependencies, extension/native-host protocol, security boundaries, package formats and current Qt/KF compatibility.

**Phase 1 — KUB contracts:** JSON schemas and tests for shared capabilities, desktop/compact profiles, browser-engine boundaries and PBI messages. No runtime service yet.

**Phase 2 — Plasma integration:** package PBI extension/native host with Chromium variants; verify discovery, permissions, lifecycle, browser identity and fail-closed behavior.

**Phase 3 — desktop Chromium shell:** prototype shared KUB navigation and KDE service adapters; compare with Falkon UX; retain Chromium's native security services.

**Phase 4 — adaptive shell:** port selected Angelfish Kirigami patterns into a responsive Chromium UI; validate touch, keyboard, accessibility, rotation, scaling and compact window sizes.

**Phase 5 — Stage3 qualification:** headless contract tests, Plasma Nano/KWin Wayland integration, desktop regression, software GPU fallback, board-specific input/graphics and package/update tests.

Acceptance requires reproducible builds against pinned Qt/KF/Plasma/Chromium revisions, passing unit/integration/accessibility/security tests, no duplicate privileged ownership, no cross-engine profile-secret sharing, and successful Plasma Nano plus board qualification. No phase is considered runtime-complete based on metadata or JSON validation alone.

## Safety and current implementation status

This document and its companion JSON are architecture/audit records only. No source trees were cloned, no KDE project was built, no extension/native host was installed, no browser was launched, and no device was modified. Production signing, enrollment, firmware flashing, recovery and release activation remain disabled.
