# ChromiumOS browser, firmware, kernel and Lacros integration audit

## Scope and disposition

This increment assimilates six user-owned repositories and the supplied Lacros lifecycle references into Stage3 as pinned, risk-classified metadata. It does **not** copy upstream source trees, execute their scripts, build firmware or kernels, install extensions, deploy desktop environments, or modify any ChromiumOS image/device.

Machine-readable records:

- [Browser/platform component registry](../integrations/browser-platform-engines.json)
- [Lacros lifecycle record](../integrations/lacros-lifecycle.json)

All six repositories are pinned to the observed fork-head commit. A pin is an audit identity, not a statement that the code is trusted, current, licensed for redistribution, or compatible with a target board.

## Repository assessment

| Repository | Role | Disposition |
|---|---|---|
| [ChromeX](https://github.com/Interested-Deving-1896/ChromeX) | Quickshell/niri ChromeOS-inspired Linux desktop | UX reference only. README says the project is incomplete, development is winding down, and installation is TODO. No license declared. |
| [ChromeOS-Linux](https://github.com/Interested-Deving-1896/ChromeOS-Linux) | Linux-hosted ChromiumOS system UI/browser in X11 | Historical reference. GPL-3.0; observed fork head is from 2021. Not canonical ChromiumOS source or a current browser baseline. |
| [cros-firmware-builder](https://github.com/Interested-Deving-1896/cros-firmware-builder) | Coreboot, Depthcharge, EC and firmware image build | Critical-risk, read-only design review. Its builder sources component scripts and generates board-specific ROM images; Makefile also builds a Docker image and launches QEMU. No build or flash. |
| [ChromeOS-AutoStart](https://github.com/Interested-Deving-1896/ChromeOS-AutoStart) | ChromeOS startup command extension | Critical-risk quarantine. Its manifest requests `terminalPrivate` and embeds the Secure Shell extension identity key; its service worker opens a startup window to execute configured commands. Do not install, enable, or use as a Stage3 startup mechanism. |
| [linux-chromeos-kernel](https://github.com/Interested-Deving-1896/linux-chromeos-kernel) | Downstream ARM64 Chromebook kernels/configs | Critical-risk, historical/board-specific reference. Its RRU recipe explicitly says work in progress/not ready, copies artifacts into `/boot`, and invokes `vbutil_kernel` with development keys. Not an approved Stage3 kernel provider. |
| [chromeos-linux-nixos](https://github.com/Interested-Deving-1896/chromeos-linux-nixos) | Prebuilt Ash on NixOS with Linux D-Bus bridges | Experimental host-integration reference. It is not a ChromiumOS image builder and does not replace native manifest, board, kernel, firmware, verified-boot or update workflows. No prebuilt binary is imported. |

## Pipeline mapping

The registry links safe *reference roles* into the existing Chromium Browser and ChromiumOS Git-Source-to-Qt/KDE workflows:

- ChromeOS-Linux provides historical Linux-hosted browser/system-UI build research.
- ChromeX provides a ChromeOS-inspired desktop UX reference for KDE-facing design comparison; it is not a KDE dependency and is not Ash.
- chromeos-linux-nixos provides experimental host-side Ash/D-Bus compatibility research for ChromiumOS developer workflows.
- cros-firmware-builder is exposed only to a firmware design-review lane.
- linux-chromeos-kernel is exposed only to a board/kernel research lane.
- ChromeOS-AutoStart is exposed only to a security-review lane.

These mappings do not imply that each repository is compiled by Qt/KDE pipelines. Firmware, kernel and startup-extension sources are explicitly excluded from those build paths.

## Lacros lifecycle: discontinued, not a supported Stage3 target

Lacros (Linux And ChRome OS) historically separated the Chrome browser from the Ash system UI. The two processes communicated over crosapi; this was a Chromium architecture experiment, not a separate source-of-truth browser project.

Google announced on 12 July 2024 that it was ending the experiment and that Lacros would no longer be supported on ChromeOS M128. The Chrome Enterprise *Lacros Availability* policy is marked deprecated and documents support only through ChromeOS version 130. Current Chromium architecture documentation labels Lacros deprecated/being deleted and describes the integrated Ash Browser path.

Accordingly:

- Do not enable Lacros policy values or feature flags.
- Do not package or launch Lacros as a supported Stage3 browser.
- Preserve native Ash/Chrome and the canonical ChromiumOS platform architecture.
- Keep the supplied articles and blog as historical explanations; Google support, Chrome Enterprise policy metadata and current Chromium source documentation take precedence.
- If browser/OS process separation is revisited, design a new upstream-supported architecture and compatibility contract rather than reviving Lacros by assumption.

Primary references:

- [Google support announcement, 12 July 2024](https://support.google.com/chromeos-beta/thread/284972520/ending-support-for-lacros-experimental-version-of-chrome-browser-for-chromeos?hl=en)
- [Chrome Enterprise Lacros Availability policy](https://chromeenterprise.google/policies/lacros-availability/)
- [Current Chromium browser/ChromeOS architecture documentation](https://chromium.googlesource.com/chromium/src/+/refs/heads/lkgr/docs/chromeos/code.md)
- [Chromium Lacros architecture background](https://chromium.googlesource.com/chromium/src/+/5e87dfef0c85687ea/docs/lacros.md)
- [Chrome Unboxed, July 2024](https://chromeunboxed.com/google-is-shutting-down-lacros-the-standalone-browser-for-chromebooks/)
- [Android Enterprise community discussion, July 2025](https://www.androidenterprise.community/chromeos-general-discussions-18/lacros-2267)
- [Abhijeet K: What is LaCrOS?](https://abhijeetk.github.io/What-is-LaCrOS/) (historical technical explanation, 2021)\n- [blueboxd Chromium legacy Lacros document](https://github.com/blueboxd/chromium-legacy/blob/master.lion/docs%2Flacros.md) (third-party historical archive; not current upstream authority)

## Non-negotiable platform boundaries

ChromiumOS remains authoritative for the canonical manifest, boards, ChromiumOS kernel, firmware/EC, verified boot, recovery, A/B updates and rollback. Chromium Browser source remains canonical at `https://chromium.googlesource.com/chromium/src`; ChromiumOS manifest remains canonical at `https://chromium.googlesource.com/chromiumos/manifest`.

No firmware build, firmware flash, EC mutation, kernel build/install/activation, signing, key use, extension install, startup command execution, enrollment change, image build, or device mutation is authorized by this metadata assimilation.

## Validation

The new validator checks the six immutable source pins, pipeline classifications, license/provenance status, critical-risk quarantines, and the prohibition on automatic build/install/flash/signing/startup actions. Fixture tests exercise these invariants. CI validation does not execute any upstream source.


The offline contract validator and fixture suite are wired into `.github/workflows/validate-project-inventory.yml`; this CI gate checks metadata and policy only, never executes the six upstream repositories.
