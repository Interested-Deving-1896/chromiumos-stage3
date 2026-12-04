# Liqxanmod as the ChromiumOS-stage3 kernel provider

## Intended default

Liqxanmod is the preferred/default kernel provider for ChromiumOS-stage3.
The provider selection is recorded in `kernel/provider.json`. This is a
provider declaration and integration contract; the current `build.sh` does
not yet consume it or build a Liqxanmod-derived ChromeOS kernel.

## Why a direct kernel replacement is not valid

The Liqxanmod build driver currently fetches XanMod's kernel tree from
`gitlab.com/xanmod/linux`, resolves Liquorix patch versions dynamically, and
uses general Linux Kbuild/install behavior. ChromiumOS-stage3 currently builds
the `reven` Stage 3 environment and follows a ChromiumOS release/board build
flow. A generic XanMod kernel image cannot be copied into a ChromeOS kernel
partition or treated as a drop-in replacement.

The ChromiumOS adapter must instead use the matching Google ChromiumOS kernel
source/release branch as the authoritative base, then apply only the
Liqxanmod features and patch/configuration subset proven compatible with that
branch and board. It must preserve ChromeOS kernel ABI expectations, module
signing and packaging, firmware/device support, kernel command line, and
vboot image generation.

## Ownership boundary

- **Liqxanmod** is the preferred kernel policy/provider and supplies the
  hybrid XanMod + Liquorix/Zen feature set.
- **ChromiumOS kernel source** remains the authoritative compatibility base
  for the selected ChromeOS release and board.
- **ChromiumOS-stage3** owns release/board selection, integration patches,
  packaging, image assembly, and build evidence.
- **BDFS** owns filesystem/storage and immutable-root orchestration. It does
  not replace ChromeOS kernel partitions or vboot.
- **LKF/LKM** can provide shared kernel build and lifecycle abstractions, but
  the ChromeOS adapter must retain ChromeOS-specific build and signing steps.

## Required implementation stages

1. Read and pin the ChromeOS release manifest, board, kernel branch, and exact
   source commit. The current build script names release R144 and board
   `reven`; these values must become explicit, validated build inputs rather
   than hidden constants.
2. Add a ChromeOS-specific Liqxanmod feature adapter. It must reject patches
   that do not apply cleanly or fail kernel config/ABI checks; do not force
   patch application or silently omit required ChromeOS patches.
3. Define a conservative board configuration and CPU baseline. Do not derive
   target CPU flags from the build host.
4. Build the kernel and modules through the ChromiumOS toolchain/package
   system. Do not call Liqxanmod's host-install path.
5. Generate ChromeOS-compatible kernel artifacts and sign them through the
   established vboot process using authorized external signing infrastructure.
   No private production keys may enter the repository or CI logs.
6. Validate kernel/rootfs A/B pairing, GPT boot attributes, verified boot,
   rollback, recovery, update interruption, powerwash, DLC, and board hardware.
7. Keep the existing ChromeOS kernel as the fallback until the full matrix
   passes. Promote Liqxanmod to the booted default only through a separately
   reviewed, signed image release.

## BDFS relationship

BDFS may become the default filesystem/storage framework independently of the
kernel provider. The target architecture remains DwarFS for immutable root
payloads and Btrfs for mutable stateful data, with Btrfs not required for
boot or recovery. Preserve raw signed kernel A/B/C partitions and the existing
vboot/GPT/update machinery. The DwarFS root path remains gated by the verified
boot and dm-verity prototype documented in the BDFS integration PR.

## Safety

This design does not alter an installed system, disk partition, firmware
setting, Secure Boot/vboot policy, signing key, or production kernel. It does
not enable an unverified kernel image. The provider declaration is not yet
wired into `build.sh`; that requires the adapter and validation work above.
