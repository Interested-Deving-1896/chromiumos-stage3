# BDFS Verified-Root and dm-verity Integration

**Status:** design proposal; no production boot-path changes are enabled by this document.

## Purpose

ChromiumOS-stage3 should consume BDFS's verified-root capabilities through a
ChromiumOS-specific adapter. BDFS may own storage policy, immutable image
orchestration, verity manifest generation/validation, and lifecycle coordination.
It must not replace ChromiumOS verified boot (vboot), signed kernel handling,
GPT attributes, board-specific partition layouts, or ChromeOS update/rollback
semantics.

The shared BDFS design is documented in
[btrfs-dwarfs-framework: verified-boot-verity.md](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/blob/main/boot/doc/verified-boot-verity.md)
and proposed in [BDFS PR #233](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/pull/233).

## Preserve the ChromiumOS contract

The existing ChromiumOS layout and boot process remain the compatibility
baseline. In particular:

- Preserve signed kernel A/B/C partitions and the firmware/vboot interpretation
  of their GPT attributes.
- Preserve rootfs slot pairing, board-specific sizes and offsets, and the
  existing dm-verity metadata and root-hash trust chain.
- Preserve A/B update, rollback, recovery, powerwash, DLC, and verified boot
  behavior.
- Do not require the stateful partition or Btrfs to be available to verify or
  mount the boot root.
- Keep EFI and recovery behavior platform-compatible.
- Do not repartition or migrate an installed device as part of this work.

## Target architecture

BDFS should provide a versioned manifest and profile API. ChromiumOS-stage3
provides the board-aware adapter that maps this logical description onto
ChromiumOS partition identities and boot metadata.

The initial candidate for DwarFS is a DwarFS image stored as an immutable block
image. The early boot environment would create a read-only dm-verity mapping
over that image and mount DwarFS only through the verified mapping. This is
conditional: the selected DwarFS implementation, required userspace/FUSE
components, kernel support, and root handoff must all be proven in the target
initramfs. A DwarFS file mount is not automatically dm-verity protected merely
because the file has a checksum.

The expected root hash and all verity parameters must be authenticated by the
existing trusted boot metadata chain. Data and hash block sizes, hash-tree
offset, data-block count, algorithm, salt, verity format, image length, image
identity, and slot identity must be explicit and validated. Missing or
unsupported values must fail closed.

The first implementation should be an opt-in compatibility experiment on
disposable VM images. Keep the current ChromeOS rootfs format available and
bootable throughout.

## Project integration boundaries

| Project | Intended use in this repository |
|---|---|
| BDFS (btrfs-dwarfs-framework) | Primary storage and verified-root orchestration; versioned manifests and common policy |
| go-dmverity | Evaluate ChromeOS legacy-format parsing, hash-tree compatibility, signature handling, and device activation; pin and test before adopting |
| dracut-verity | Generic dracut reference/adapter only; ChromiumOS-stage3 must not assume dracut is ChromiumOS's initramfs |
| verity-hash | Independent build/CI cross-check against veritysetup and kernel behavior |
| verity-squash-root | Reference for signed EFI + verified SquashFS boot; SquashFS is not a DwarFS drop-in |
| Project-VerityOps | CI patterns for tamper tests, SBOM, provenance, and security gates |
| meta-avb | Optional Yocto/AVB build adapter, separate from ChromiumOS vboot |
| fec-standalone-for-AVBTool | Optional AVB-only FEC tooling; not a generic dm-verity dependency |
| ex_verity | Nerves/Raspberry Pi reference only; board assumptions must not leak into ChromiumOS |
| image-utils | Disposable VM image build/test utilities after script and license review |
| verity | Android compatibility tools only; assess individually |
| secure_boot | QEMU/Debian Secure Boot documentation/test reference, not a production boot implementation |
| dm-verity | Exclude/quarantine: its README describes disabling dm-verity, forced encryption, and Secure Boot, directly conflicting with this design |
| modelwrap | Unclassified until source, purpose, license, and provenance are established |

Upstream code must be pinned to immutable revisions, retain license notices, and
be integrated through small adapters or submodules/vendor directories. Do not
copy every repository into the runtime boot directory.

## Required implementation gates

### 1. Baseline audit

- Capture the exact current ChromiumOS partition map, verity format, root-hash
  source, kernel command line, vboot metadata, and board overlays.
- Identify which current build targets produce rootfs images and hash metadata.
- Record current update, rollback, recovery, DLC, and powerwash invariants.
- Record the exact ChromiumOS-stage3 build integration points before editing them.

### 2. Manifest and adapter

- Define a schema-versioned BDFS manifest with authenticated root-hash metadata.
- Define explicit board/profile capability checks; reject unsupported profiles.
- Resolve partition devices from the board adapter, never from hard-coded
  /dev/sdX names.
- Reject unknown algorithms, invalid geometry, mismatched image lengths, and
  unauthenticated metadata.

### 3. DwarFS prototype

- Build deterministic DwarFS images.
- Generate dm-verity trees with a pinned interoperable tool.
- Compare root hashes and trees against upstream veritysetup.
- Activate a read-only mapping in disposable early userspace and mount DwarFS
  only from that mapping.
- Prove the mount survives root handoff and cannot fall back to an unverified
  source. If this cannot be proven, retain the existing rootfs format.

### 4. Security and lifecycle tests

- Positive boot with valid image, metadata, and signatures.
- Negative boot after independently modifying data blocks, hash blocks,
  root hash, signature, salt, offsets, block sizes, and manifest fields.
- Attempt to replace both image and root hash without trusted authorization.
- Interrupt updates at every boundary; test slot rollback and recovery.
- Test powerwash and DLC retention behavior.
- Confirm stateful Btrfs failure cannot prevent trusted root verification or
  independent recovery.

### 5. Board/VM validation and rollout

- Run tests in disposable VM images first.
- Add board-specific tests for each supported ChromiumOS target.
- Keep the experiment opt-in until all security and lifecycle gates pass.
- Do not alter existing installed disks, partition tables, firmware settings,
  signing keys, or production defaults.
- Publish SBOM, source pins, licenses, provenance, reproducibility results,
  and test evidence before considering enablement.

## Safety constraints

No dm-verity/AVB/Secure Boot bypasses. No weakening of vboot. No production
private keys in source control or ordinary CI variables. No live-device
partition migration. No default switch from ext-backed ChromiumOS rootfs until
the new profile is demonstrated equivalent or stronger and passes the complete
board matrix.
