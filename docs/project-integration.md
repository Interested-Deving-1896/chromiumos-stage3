# ChromiumOS adjacent-project integration plan

This plan records the 20 requested repositories in [`integrations/chromiumos-projects.json`](../integrations/chromiumos-projects.json). It is an integration inventory, not a vendoring instruction. Each project keeps its own upstream, license, release cadence and maintenance boundary.

## Integration layers

| Layer | Projects | Intended responsibility |
|---|---|---|
| Developer workflow | `cro3` | Human-facing checkout, build, test and DUT/Servo workflow frontend |
| Build system | `cros-bazel` | Evaluate Bazel build backend alongside the existing ChromiumOS/Portage flow |
| Platform source | `crosh`, `chromiumos-platform2-daily-mirror` | Reviewed platform2 source inputs through the ChromiumOS manifest |
| Kernel and drivers | `Cross-compile-kernel-drivers` | Isolated cross-build adapter for target-matched, signed kernel modules |
| Firmware and EC | `cros-firmware-builder`, `crosec-rs`, `scripts` | Isolated firmware build, EC tooling and explicitly opt-in maintenance |
| Guest integration | `cros-guest-tools` | Optional packages for supported Fedora guests |
| Recovery and metadata | `crosdl`, `chromeos-update-directory`, `cros-updates`, `crosreleasenotifier` | Download frontend, validated metadata, informational catalog and host notifications |
| Experimental boot | `CrOS-Flex-NestedGPT` | Separate experimental profile; never the default ChromeOS boot path |
| Recovery-image modification | `RecoMod` | Quarantined, metadata-only recovery tooling; excluded from builds and images pending key and security review |
| Enrollment automation | `CrOSser`, `CrOSser-Flex`, `Cr3nroll` | External, manual-only utilities pending security and credential review |
| Privilege modification | `sudoCrosh` | Security research only; excluded from production images |
| Legacy distribution | `cros-distribution-system` | Isolated legacy review; not a ChromiumOS update service |

## Required implementation sequence

1. **Pin and audit:** verify each fork's canonical upstream, current branch, immutable revision, license, notices, open security issues and fork divergence. The manifest pins the inspected fork heads as an initial baseline; it does not claim every fork is current with upstream.
2. **Define adapters:** add one adapter at a time with explicit inputs/outputs, supported board/architecture/release matrix, dependency lock and failure behavior.
3. **Build-only CI:** validate manifests and metadata first; build tools in isolated runners with no host installation, firmware writes, partition writes, enrollment actions or production credentials.
4. **Integration tests:** test against R144/reven initially, then expand only when board and release compatibility is demonstrated. Preserve upstream ChromiumOS source authority.
5. **Image packaging:** include only reviewed runtime components required by the image. Host tools, web services, data catalogs, development utilities and experimental boot paths stay outside the default image unless separately justified.
6. **Release gates:** require reproducible builds, license/provenance checks, security review, image verification, vboot signing, A/B slot pairing, rollback and recovery tests before any bootable release.

## Hard safety boundaries

- **Liqxanmod:** remains the preferred kernel provider declaration. ChromiumOS kernel source and release branch remain authoritative; a ChromeOS-specific adapter must preserve config, ABI, module packaging, firmware dependencies and vboot expectations.
- **Kernel drivers:** cross-compilation alone does not establish compatibility. Match the exact target kernel build, config, toolchain and ABI; validate module signatures and never auto-load.
- **Firmware/EC:** build artifacts only. No flashing, write-protect changes, EC commands that mutate device state, or production signing-key access in CI.
- **Enrollment and privilege tools:** `CrOSser` documents hardcoded credentials being typed through USB HID; `Cr3nroll` is an enrollment utility; `sudoCrosh` changes privilege boundaries. None may be auto-run or included in production images.
- **Nested GPT:** its custom kernel/initramfs path remains a separate experiment. It must not bypass or replace ChromeOS verified boot, recovery, rollback or partition layout.
- **RecoMod:** the pinned fork is stale (last commit 2023) and its tree contains numerous apparent private vboot, firmware and EC key files. Its scripts can disable rootfs verification, modify recovery images and GPT partitions, alter GBB/VPD/crossystem settings, write internal storage, and change ptrace policy. Treat embedded private-key material as exposed: never use or redistribute it; the key owner must determine provenance and rotate/revoke as appropriate. Do not clone into build jobs, execute, package, or flash anything from this project. Metadata-only quarantine remains until a complete offline audit, key cleanup, and explicit recovery workflow approval.
- **Updates:** download/catalog/notification tools are not update trust roots. Validate signatures and provenance independently; do not connect legacy distribution infrastructure to device update channels.
- **Platform2:** consume through a reviewed ChromiumOS manifest pin. A daily mirror is not automatically canonical upstream or a substitute for ChromiumOS source governance.

## Stage3 build and release security gate

A read-only review of the current `build.sh` and `.github/workflows/build.yml` found issues that block expanding or treating the automated build/release path as production-safe:

- `build.sh` creates a temporary account with a fixed password and grants it passwordless sudo. Remove fixed credentials and replace broad privilege escalation with a dedicated, unprivileged build identity and narrowly scoped setup.
- The legacy workflow previously ran `sudo ./build.sh`, giving repository-controlled shell code root privileges on the runner.
- The workflow previously referenced mutable third-party action tags and could publish a non-prerelease release without a complete provenance gate.
- The build script resolves a ChromiumOS release branch dynamically, downloads a moving Arch bootstrap image, and clones external repositories without a complete immutable lock and verification contract. Pin exact revisions and verify trusted checksums/signatures.
- Review disabled Portage sandbox-related protections, direct overlay/ebuild edits, hard-coded DNS, broad package mutations and cleanup/umount behavior. Prefer documented, patch-pinned changes and fail-closed cleanup.
- The kernel provider manifest is declarative only. It must not affect build selection until a ChromeOS R144/reven adapter validates source authority, config, ABI, modules, signing, vboot, A/B pairing, rollback and recovery.

### Containment applied in this PR

The legacy workflow is now **hard-disabled**:
- it is retained only as a manually discoverable `workflow_dispatch` placeholder;
- its only job has the unconditional GitHub Actions expression `if: ${{ false }}`;
- it contains no checkout, build, artifact-upload, or release steps;
- the validator rejects removal of the hard-disable condition or reintroduction of the privileged legacy invocation; and
- workflow permissions remain read-only.

Do not add a repository variable or manually enable the old build. The legacy `build.sh` remains unsafe and is not an approved build implementation. The previous variable-based gate was deliberately replaced because an operator could accidentally re-enable the unsafe script.

**Required before any build is enabled:** eliminate fixed credentials and broad passwordless sudo; remove root execution of repository scripts; pin and verify all source/toolchain inputs; restore and validate sandbox protections; separate build and release workflows; require protected release approval and provenance; add non-mutating CI checks for shell syntax, privilege hazards, workflow permissions, mutable action references and input pinning; and demonstrate a reproducible R144/reven build in an isolated ephemeral environment.

This is a blocking audit record, not permission to flash devices, alter firmware/partitions/verified-boot policy, access production signing keys, change enrollment state, or deploy update services. No build was executed during this review.

## Current status

All 20 projects are inventoried with immutable fork-head revisions and proposed integration classes. The first implementation increment is intentionally limited to cataloguing and validation. No source repository has been copied into the Stage3 image, no project code is executed by this plan, and no device, firmware, partition, signing key or update service is modified.


## Qt source-engine integrations

Two additional engines are defined in [`integrations/qt-source-engines.json`](../integrations/qt-source-engines.json) and documented in [`docs/chromium-qt-source-engines.md`](chromium-qt-source-engines.md): Chromium Browser Git-Source-to-Qt and ChromiumOS Git-Source-to-Qt. The first follows a Qt WebEngine release's matching Chromium snapshot and patch set. The second uses Qt 6 as a read-only source/workflow control-plane over pinned ChromiumOS manifest metadata while retaining canonical `repo`, GN/Ninja and Portage build authority. Neither engine currently builds or installs source. The 2022 Phoronix Qt WIP Gerrit changes are historical-only because they were marked DO NOT LAND. Four existing Interested-Deving-1896 Qt/Chromium repositories are recorded as pinned reference inputs, not trusted runtime dependencies.


## KDE source-engine integrations

Two KDE Plasma 6/KF6 developer-facing engines are defined in [`integrations/kde-source-engines.json`](../integrations/kde-source-engines.json) and documented in [`docs/chromium-kde-source-engines.md`](chromium-kde-source-engines.md): Chromium Browser Git-Source-to-KDE and ChromiumOS Git-Source-to-KDE. The browser path uses a KDE application layer over a Qt WebEngine release's exact compatible Chromium snapshot. The ChromiumOS path is a host-side source explorer/control-plane; it does not replace Ash, Chrome, `repo`, GN/Ninja, Portage, board workflows or verified boot.

## KPort integration

[KPort](https://github.com/Interested-Deving-1896/KPort) is pinned as a metadata-only downstream package/component integration in [`integrations/kport.json`](../integrations/kport.json), with its boundaries documented in [`docs/kport-integration.md`](kport-integration.md). BDFS remains responsible for source qualification, artifact integrity and provenance. KPort consumes verified compatible artifacts for its supported package targets; Pacstall/KDE Neon semantics do not replace ChromiumOS Portage/eBuild, and KPort does not build ChromiumOS images.


The KDE metadata viewer prototype is implemented in [`apps/chromiumos-kde-control-plane`](../apps/chromiumos-kde-control-plane). It loads the KDE, Qt and KPort JSON contracts as a local read-only view. It does not acquire source or invoke build/install/device commands. CI configures and compiles the Qt 6/KF6 application as a separate validation step.


## Chromium, GoogleChrome and ChromeOS upstream ecosystem

The requested GitHub destinations are catalogued in [`integrations/upstream-ecosystem.json`](../integrations/upstream-ecosystem.json) and documented in [`docs/chromium-googlechrome-chromeos-upstreams.md`](chromium-googlechrome-chromeos-upstreams.md). The catalog distinguishes organization pages from repositories, treats `chromium/chromium` as a GitHub mirror of canonical Chromium source, and treats the `chromeos` organization as an adjacent project catalog rather than a replacement for the canonical ChromiumOS manifest. A small explicit seed allowlist covers Chromium, Chrome developer tooling, extension samples, a ChromeOS codec component candidate and ChromeOS developer documentation. No organization-wide clone or automatic source execution is enabled.


## Owned Chromium/ChromiumOS repository ecosystem and desktop session integration

The owner's Chromium and Chromiumos GitHub search results are deduplicated in [`integrations/owned-chromium-repositories.json`](../integrations/owned-chromium-repositories.json). Search results are discovery metadata only and do not authorize cloning or use as dependencies. The four requested repositories are pinned and mapped across the Chromium Browser and ChromiumOS Qt/KDE engines in [`integrations/desktop-session-engines.json`](../integrations/desktop-session-engines.json). Union is an optional Qt/KDE style-library candidate; ChromeOS-kde and Chrome-OS-kde are host-side theme/layout references; chromeos-session is quarantined due to its insecure lock warning and privileged, moving HTTP package download. See [the detailed assessment](owned-chromium-desktop-integration.md). No installers, package scripts, or upstream build hooks are executed.


## Browser, firmware, kernel and Lacros lifecycle assimilation

Six additional user-owned repositories are pinned and classified in [the browser/platform registry](../integrations/browser-platform-engines.json). ChromeX is a Linux desktop UX reference; ChromeOS-Linux is historical X11-hosted ChromiumOS browser/system-UI research; chromeos-linux-nixos is an experimental NixOS/Ash host integration. cros-firmware-builder and linux-chromeos-kernel remain high/critical-risk read-only references; ChromeOS-AutoStart is quarantined because it requests the privileged `terminalPrivate` API and embeds the Secure Shell extension identity key. No firmware, kernel, extension, startup command, or image is built or deployed.

Lacros lifecycle is recorded in [the lifecycle contract](../integrations/lacros-lifecycle.json): Google ended the experiment and stated Lacros would be unsupported on ChromeOS M128; the Chrome Enterprise policy is deprecated and documents versions 92–130; current Chromium architecture documentation labels Lacros deprecated/being deleted. Stage3 does not enable or revive Lacros and preserves native Ash/Chrome. See the [detailed assessment](chromiumos-browser-firmware-kernel-and-lacros.md).
