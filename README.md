# chromiumos-stage3

ChromiumOS stage3 build recipe and source adaptation intended to become the
ChromiumOS family input for the BDFS OS Build Engine.

## Architecture and ownership

- **This repository** owns the ChromiumOS stage3 recipe, target-specific
  source adaptations and recipe tests.
- **BDFS** owns the shared OS-build lifecycle, immutable source/recipe locks,
  isolated execution, provenance, artifact verification and family backend
  contract. The intended integration is documented in
  [BDFS OS build family architecture](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/blob/feat/os-family-build-engine-contract/docs/os-build-engine-families.md).
- **Incus Image Server** consumes approved artifacts, performs any required
  Incus image wrapping/metadata generation and serves images. It is not the
  canonical stage3 build executor.
- **Incus Engine Subsystem (IES)** coordinates compatibility and end-to-end
  validation across BDFS, the image server and Incus runtime.

## Current build recipe

The current `build.sh` is a development recipe centered on the `reven`
board. It resolves ChromiumOS release and kernel revisions dynamically,
initializes and syncs upstream manifests, applies local compatibility
patches, builds a stage3 environment, and emits a compressed archive.

That makes this repository a useful ChromiumOS family integration candidate,
but it is not yet a reproducible BDFS backend. Before BDFS may claim a
reproducible build, the recipe must expose and record:

- immutable ChromiumOS manifest/release commit and all resolved project
  revisions;
- kernel, toolchain, depot_tools and recipe commit identities;
- board, architecture, profile and stage3 output contract;
- local patch-set digest and provenance;
- dependency/license inventory, network inputs and resource policy;
- output checksums and offline fixture coverage.

The existing workflow currently runs the recipe and creates a release. That
release path must remain separate from BDFS build execution and must not be
triggered implicitly by a BDFS build request.

## BDFS integration boundary

The future BDFS ChromiumOS backend should invoke a reviewed, pinned recipe
through an isolated family adapter. It must not shell out to an arbitrary
mutable branch, infer board support from the `reven` target, or treat a
successful stage3 build as a complete ChromiumOS image, Incus import, boot
or runtime qualification.

The initial target is `reven`. Other boards, including `arm64-generic`,
require independent source, toolchain, output and qualification evidence.
incus-image-server's existing ChromiumOS wrapper workflow must be reconciled
with this repository to avoid duplicate authoritative builds.

## Safety and release separation

The current recipe and workflow are not yet a hardened, hermetic BDFS
backend. In particular, dynamically resolved sources, network bootstrap,
privileged chroot operations and release creation require explicit review
before automation is connected. Do not add credentials, signing, publication,
mirror replication, deployment or Incus host mutations to the build adapter.

## Install

```bash
git clone https://github.com/Interested-Deving-1896/chromiumos-stage3.git
cd chromiumos-stage3
```

## Build

See [build.sh](build.sh) and the repository workflow for the current
development procedure. Running it performs a substantial networked build and
is not required for documentation or offline contract validation.

## CI

The current workflow is manually dispatchable and runs on pushes to main,
then creates a GitHub release from the generated stage3 archive. It is not
yet wired to the BDFS API.

## License

[GPL-3.0](LICENSE) © 2026 Interested-Deving-1896
