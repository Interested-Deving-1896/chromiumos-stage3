# ChromiumOS adjacent-project integration plan

This plan records the 19 requested repositories in [`integrations/chromiumos-projects.json`](../integrations/chromiumos-projects.json). It is an integration inventory, not a vendoring instruction. Each project keeps its own upstream, license, release cadence and maintenance boundary.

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

## Current status

All 20 projects are inventoried with immutable fork-head revisions and proposed integration classes. The first implementation increment is intentionally limited to cataloguing and validation. No source repository has been copied into the Stage3 image, no project code is executed by `build.sh`, and no device, firmware, partition, signing key or update service is modified by this plan.
