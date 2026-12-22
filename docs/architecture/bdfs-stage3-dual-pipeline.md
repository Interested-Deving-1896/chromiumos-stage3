# BDFS-backed dual Stage3 architecture

**Status:** architecture contract and validation scaffolding; runtime migration is not yet admitted.

## Objective

Provide one BDFS blended-namespace storage foundation for two independently built Stage3 environments:

- **Chromium Browser Stage3** owns Chromium browser source, DEPS resolution, browser-specific toolchains, browser tests and browser artifacts.
- **ChromiumOS Stage3** owns the ChromiumOS manifest, overlays, board/platform components, kernel, SDK/board sysroots and OS image artifacts.

The shared namespace unifies filesystem storage, staging and provenance. It does not unify source authority, dependency graphs, toolchains, release channels, build results or qualification.

## BDFS integration boundary

BDFS documents a writable BTRFS upper layer and read-only DwarFS lower image layer(s), with reads preferring upper then lower and writes directed to the upper layer. The upper layer is suitable for mutable worktrees and build state. Lower layers are suitable only for immutable, content-addressed snapshots such as verified source/toolchain caches.

The Stage3 adapter must consume BDFS as a storage namespace, not reinterpret it as a distribution package manager or replace ChromiumOS's native SDK/Chromite/Portage semantics.

### Observed BDFS CLI contract and unresolved isolation detail

The current BDFS CLI source documents this interface:

- Kernel-capable path: `bdfs blend mount --btrfs-uuid <uuid> --dwarfs-uuid <uuid> --mountpoint <path>`.
- The CLI first requests the kernel `bdfs_blend` path. It retries with the userspace backend only when the kernel request returns `ENODEV`; other errors fail closed.
- Userspace fallback requires all three explicit paths: `--btrfs-mount <upper-subvolume-path>`, `--dwarfs-image <image-path>` and `--work-dir <path-on-the-upper-filesystem>`. The userspace path is based on DwarFS FUSE plus `fuse-overlayfs`.
- Teardown is `bdfs blend umount --mountpoint <path>`; the daemon's userspace teardown must remove the overlay before the private DwarFS lower mount.

These are source-inspected interface facts, not a claim that the Stage3 environment has mounted BDFS. In particular, the kernel mount CLI accepts partition UUIDs and a mountpoint, while the userspace request carries an explicit BTRFS upper path. The Stage3 profiles' separate upper-subvolume declarations therefore remain a desired isolation contract, not yet a proven mapping for both drivers. Before runtime admission, BDFS must demonstrate how two independent Stage3 upper subvolumes are selected and attached in the kernel path, or Stage3 must use a separately qualified per-pipeline userspace mount arrangement. Do not infer per-pipeline upper isolation from two profile JSON values alone.

The BDFS source reference inspected for this contract is the repository's current CLI/kernel/daemon implementation, including `userspace/cli/bdfs_mount.c`, `include/uapi/bdfs_ioctl.h`, `userspace/daemon/bdfs_jobs.c` and `kernel/btrfs_dwarfs/bdfs_blend.c`. The runtime acceptance tests must exercise the actual selected driver and two concurrent, distinct upper paths.

Three BDFS hierarchy boundaries remain distinct:

1. Git repository/source hierarchy.
2. Installed RootFS or chroot hierarchy.
3. BTRFS/DwarFS storage hierarchy.

A BDFS filesystem-hierarchy profile does not define repository layout or BTRFS subvolume topology. Stage3 therefore has its own versioned pipeline profile and maps it to BDFS storage through an explicit adapter.

## Namespace layout

The initial contract reserves separate writable upper subvolumes:

- `/stage3/chromium-browser`
- `/stage3/chromiumos`

Each pipeline may mount the shared BDFS blend namespace, but it must not write into the other pipeline's subtree. Immutable DwarFS lower layers may provide pinned common source snapshots, toolchain inputs or build caches only after provenance and digest verification. A lower-layer object is never modified in place; changes create a new immutable object and a new reference.

The two upper-subvolume declarations are not runtime-qualified until the adapter proves that the selected BDFS driver maps each pipeline to its intended BTRFS subvolume. If the selected driver cannot enforce that mapping, the adapter must reject admission rather than silently share one writable upper.

Each pipeline emits artifacts under its own namespace:

- `artifacts/chromium-browser/<source-revision>/<build-id>/`
- `artifacts/chromiumos/<manifest-revision>/<board>/<build-id>/`

The browser-to-OS handoff is an explicit artifact contract: ChromiumOS may consume only a browser artifact whose source revision, digest, toolchain identity, test evidence and qualification state are pinned. Browser milestone numbers and ChromiumOS platform/release identifiers remain separate.

## Chroot and SDK creation

The migration is staged:

1. **Contract-only (this change):** define the shared namespace and both pipeline profiles; validate ownership and safety invariants in CI.
2. **BDFS capability admission:** verify the BDFS kernel module, daemon, CLI and blend mount on a disposable supported Linux host; verify read/write/copy-up/whiteout/readdir behavior and mount teardown. Test two independent upper subvolumes concurrently, including a negative cross-write test. Do not infer runtime availability from schema validity or documentation.
3. **Disposable RootFS adapter:** create a temporary BTRFS upper and verified DwarFS lower images; mount the blend namespace at explicit staging roots; create the browser build environment and ChromiumOS SDK/chroot as separate consumers. The adapter must pass explicit upper/lower/work paths for the userspace backend and must not treat a kernel mount as isolated until its subvolume mapping is demonstrated.
4. **Chromium Browser Stage3 qualification:** pin browser source/DEPS/toolchain inputs, build and test in its own namespace, produce a provenance manifest and immutable artifact.
5. **ChromiumOS Stage3 qualification:** pin manifest/overlay/kernel/board/toolchain inputs, build and test in its own namespace, produce OS artifacts and provenance.
6. **Artifact handoff:** validate and consume a qualified browser artifact from ChromiumOS without sharing writable build state.
7. **Retirement:** only after equivalent build evidence exists, consider replacing the existing ChromiumOS chroot bootstrap. Until then, the existing R158 builder remains an independent legacy path and is not silently rewritten.

## ChromiumOS SDK constraints

The current R158 builder uses ChromiumOS `repo`, `cros_sdk`, `setup_board`, Chromite and Portage. These remain the authority for SDK and board sysroot creation. BDFS provides storage and snapshot semantics around their explicit staging roots; it must not patch away profile errors, rewrite upstream profiles, or substitute an unqualified distro profile.

The existing builder currently includes direct profile/ebuild edits. Those are not accepted as part of this architecture migration. Any future cleanup must be a separate, source-backed change with exact-head tests and a demonstrated clean-up/rollback boundary.

## Safety and admission

- Contract validation does not mount BDFS, load kernel modules, mutate host filesystems or create a real SDK.
- No writes to host `/`, `/usr`, `/etc`, `/boot`, EFI/NVRAM or live BTRFS subvolumes.
- No destructive BTRFS operation, DwarFS demotion, firmware signing, device flash, production activation, release publication or mirror propagation.
- Build jobs remain disabled until disposable BDFS mount qualification passes.
- Schema/profile validation is not a successful chroot, SDK, browser build or ChromiumOS image build.
- Browser and OS builds have separate workflow identities, artifact namespaces, caches and qualification gates.
- No release or artifact promotion occurs automatically.

## Acceptance criteria

- Both profiles validate against the Stage3 schema and cross-profile invariants.
- The browser and OS roots, artifact namespaces and source authorities are distinct.
- BTRFS is declared as the writable upper; DwarFS lower objects are immutable and digest-pinned.
- The actual BDFS driver proves separate upper-subvolume isolation under concurrent use, including negative cross-write tests and clean teardown.
- A disposable-host test proves BDFS mount behavior before either build pipeline uses it.
- Each Stage3 can be created and qualified independently.
- ChromiumOS consumes only an explicitly pinned and qualified Chromium Browser artifact.
- Existing R158 intake and Incus contract validations remain independent of this contract-only change.
