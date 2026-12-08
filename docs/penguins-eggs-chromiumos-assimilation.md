# Penguins-Eggs ChromiumOS capability assimilation

## Scope

This imports the ChromiumOS-specific capability design from `Interested-Deving-1896/penguins-eggs` branch `all-features` and the companion `penguins-eggs-book/chromiumos` documentation into `chromiumos-stage3`. It is not a wholesale transplant of the Penguins-Eggs TypeScript application: Stage3 is a shell-oriented Gentoo/ChromiumOS build environment and does not provide the original application runtime/utilities.

The machine-readable contract is [chromiumos-capabilities.json](../integrations/penguins-eggs/chromiumos-capabilities.json).

## Imported capability map

| Source | Capability retained | Stage3 disposition |
|---|---|---|
| `src/classes/pacman.d/chromiumos.ts` | Portage/Chromebrew detection, package DB inspection, derivative/board discovery, initrd/EFI capability reporting | Reimplement natively as read-only discovery. Do not import shell-string package mutation or Calamares paths. |
| `src/classes/ovary.d/cros_verity.ts` | dm-verity tree/root-hash concepts, verification, read-only root and overlay distinction | Design input to verified-rootfs pipeline; isolated image inputs only, no live-host mount changes. |
| `src/classes/ovary.d/cros_image.ts` | GPT, kernel/rootfs partition and EFI fallback concepts | Quarantined design reference. Development-key defaults, direct `dd`, simplified layout and missing complete A/B/recovery model are rejected. |
| `src/classes/ovary.d/cros_flavour.ts` | Browser-flavour registry and branding metadata | Declarative metadata only; no latest-release download, extraction, custom build, install or symlink. |
| `packaging/gentoo` | Gentoo overlay/ebuild structure | Reference only. The inspected ebuild packages Penguins-Eggs, not the Stage3 base; not copied as a Stage3 package. |
| `packaging/chromiumos` | ChromiumOS overlay and Chromebrew recipe locations | Individual recipes audited below; none is imported as a Stage3 base package. |
| Companion book `chromiumos/README.md` | Derivative, architecture, directory, package and image-production map | Reconcile against actual Stage3 source tree; upstream paths are not Stage3 paths. |

## Recorded source objects

- Package manager blob: `e80b2b3695ab3ea5127386a25e807a99f926a775`
- dm-verity blob: `bce3e767eb0af434204dd2a9a3371b43ce48b476`
- image builder blob: `4016e95d3d8c298225c2491c68ddbf9f0946c123`
- flavour registry blob: `965b16977f4b98e0d507b576d4e51ed2a7358db7`
- Gentoo ebuild blob: `be55debc1b982f4597a726b8c6d9e15b87f22253`
- ChromiumOS Chromebrew recipe blob: `639d00bc3e217e46e59e53d3a250c990584d01fc`
- ChromiumOS overlay ebuild blob: `5e74c6d5dfd915b30db96b698998ac2b0a02bf07`
- ChromiumOS overlay metadata blob: `6e012f5e578bb42a7c767c50ea680d1b3de2cb67`
- Book README blob: `205b4a7b5514926e7b52683b8da0cbb964bf9f54`
- Book PDF blob: `0026a0c20e6803fd7935bbc0ac8da326870e4367`

These are inspected Git blob identities, not a claim that the entire branch is frozen/audited. Preserve per-file license headers for any later code transplant. The companion PDF exists as a separate 126,542-byte artifact; the Markdown README remains the parsed source used for this assimilation, so the PDF is tracked but not treated as independently reconciled content.

## ChromiumOS packaging recipe audit

### Chromebrew recipe

The only file under `packaging/chromiumos/chromebrew` is `penguins_eggs.rb`. It packages the Penguins-Eggs live-image/remastering application, not ChromiumOS Stage3. The recipe declares x86_64-only compatibility and downloads a versioned GitHub release archive, but its `source_sha256` is literally `FIXME`. That makes the source integrity declaration incomplete and is a hard rejection for any trusted package pipeline. Its install routine copies the application tree and creates an `eggs` command symlink; its post-install text recommends privileged application configuration. No part of this recipe is imported or run.

### ChromiumOS Portage overlay

The overlay contains one `app-misc/penguins-eggs` ebuild plus maintainer metadata. The ebuild also packages Penguins-Eggs, declares live-image tooling and Node.js dependencies, and emits post-install guidance for Chromebrew/Gentoo Prefix. It is not a Stage3 base-system package or a ChromiumOS kernel/rootfs component. The metadata file is descriptive and identifies the upstream project; it does not provide a Stage3-specific trust or compatibility contract. Keep this overlay reference-only.

### Packaging disposition

Neither recipe is suitable as a Stage3 package input. The Chromebrew recipe's placeholder checksum alone blocks trust; both recipes target the remastering application rather than Stage3. Reconsider only after a separate package-engine design establishes immutable source revisions, verified digests/signatures, license review, dependency closure, board/architecture support and a sandboxed install test. Never run package install hooks during this assimilation.

## Stage3-native architecture

### Package/environment discovery

Report derivative/release, board, architecture, cros_sdk marker, ChromiumOS overlay, Portage executable/repository/database, Chromebrew presence, initramfs tools and probe version. Command presence is not proof of a complete/safe package environment. The initial probe is read-only; package installation/removal is excluded. Fixture tests exercise both a ChromiumOS-like profile and an unknown host without modifying the host filesystem.

### dm-verity and rootfs

Separate artifact tree generation, immutable root-hash metadata, verification before promotion, read-only-root observation and writable overlay state. Bind root hash, salt, block sizes, data size, hash-tree digest, kernel command line, slot, board, release and source revision. Generic dm-verity parameters do not prove ChromeOS compatibility; verification must fail closed.

### Image layout and signing

The upstream image code defaults to development vboot keys, accepts custom key paths without a Stage3 trust policy, builds a simplified STATE/KERN-A/ROOT-A/EFI arrangement, writes with `dd`, and does not implement a complete signed A/B, rollback, recovery, firmware and board-compatibility contract. None of that image-writing/signing code is imported or run. Future image generation requires ChromiumOS-native layout review, disposable image files, no block-device targets, no production private keys in CI, and independent output verification.

### Browser flavours

Use only a declarative registry: canonical source URL and pinned ref, project/license, target architecture/ABI, build recipe identity, reproducibility, binary provenance/signature/checksum, approval state. No automatic download, extraction, build, install, symlink or branding mutation.

### Packaging and documentation

The Gentoo ebuild packages Penguins-Eggs and its Node.js/live-image dependencies; it is not a Stage3 base ebuild. ChromiumOS overlay/Chromebrew recipes remain reference-only following the audit above. The book's derivative list (ChromiumOS/ChromeOS, FydeOS/openFyde, ThoriumOS, WayneOS, Brunch) and architecture list (amd64, arm64, i386, riscv64) are discovery dimensions, not universal support claims. Board support is independent of architecture labels; EFI is not a substitute for depthcharge/vboot; Calamares availability is not assumed; krill is a product-level installer concern.

## Mandatory safety gates

1. ChromiumOS R144/reven kernel and board compatibility remain grounded in canonical ChromiumOS sources.
2. Preserve verified boot, signed A/B slots, rollback, recovery, firmware expectations, rootfs/kernel pairing, DLC, dm-verity and Powerwash.
3. Never import/use embedded or production signing keys; development keys are not production trust anchors.
4. No firmware/partition writes, flashing, enrollment or boot-policy changes, or device mutation.
5. No untrusted archive extraction or arbitrary upstream build-script execution.
6. Inputs must be immutable, provenance-recorded, hash-verified, license-reviewed and quarantined by default.
7. Btrfs mutable state is never a boot/recovery dependency.

## Status and next slices

This assimilation imports the capability contract and architectural/security mapping plus a read-only capability probe with fixture-backed JSON tests. It does not claim the Penguins-Eggs runtime was ported, an image generated, or a device flashed/boot-tested.

Remaining work: add a pinned declarative browser/source registry; define and validate dm-verity artifact metadata against immutable build manifests; design a ChromiumOS-native GPT/A/B builder after vboot review; and selectively port packages only after independent provenance, license and sandbox review.

## Upstream references

- [Package backend](https://github.com/Interested-Deving-1896/penguins-eggs/blob/all-features/src/classes/pacman.d/chromiumos.ts)
- [dm-verity](https://github.com/Interested-Deving-1896/penguins-eggs/blob/all-features/src/classes/ovary.d/cros_verity.ts)
- [Image builder](https://github.com/Interested-Deving-1896/penguins-eggs/blob/all-features/src/classes/ovary.d/cros_image.ts)
- [Browser flavours](https://github.com/Interested-Deving-1896/penguins-eggs/blob/all-features/src/classes/ovary.d/cros_flavour.ts)
- [Gentoo packaging](https://github.com/Interested-Deving-1896/penguins-eggs/tree/all-features/packaging/gentoo)
- [ChromiumOS packaging](https://github.com/Interested-Deving-1896/penguins-eggs/tree/all-features/packaging/chromiumos)
- [Companion book](https://github.com/Interested-Deving-1896/penguins-eggs-book/tree/main/chromiumos)
