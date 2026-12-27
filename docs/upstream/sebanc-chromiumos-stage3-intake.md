# sebanc ChromiumOS Stage3 upstream intake

## Source identity

- Upstream repository: [sebanc/chromiumos-stage3](https://github.com/sebanc/chromiumos-stage3)
- Upstream default branch observed during this intake: `main`.
- Upstream README describes producing a ChromiumOS Stage3 tarball for Brunch and optionally a Gentoo prefix usable from Brunch or ChromeOS developer mode.
- Upstream `BUILDING.md` documents a root-required build launched with `sudo ./build.sh`.
- Upstream `LICENSE` is GNU GPL version 3. Preserve the upstream license and attribution when importing covered material; review file-level notices and provenance before each code import.

## Intake snapshot

The following files were fetched from upstream `main` for this initial read-only review:

| Path | Blob SHA |
|---|---|
| `README.md` | `d150d8020e76d2839933485274a6985b39ca847a` |
| `BUILDING.md` | `c9f5c9c2d7389422d8619292b2af0c23636e07ea` |
| `build.sh` | `6a8177f5f7d047e282b0190099630cd6761dc4e0` |
| `LICENSE` | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |

These are content/blob identifiers, not a claim that the mutable `main` branch was pinned to an immutable commit. Before any source-code import, resolve and record the upstream commit SHA and re-fetch all candidate files at that commit.

## Initial classification

| Upstream material | Classification | Rationale |
|---|---|---|
| README project purpose | Adapt as provenance/context | Describes a Brunch-oriented generic Stage3 tarball and optional Gentoo prefix; this fork has a broader Reven/ChromiumOS-Core and Chromium-Core architecture. |
| BUILDING.md | Reference only | Requires root and launches the upstream builder directly; it is not a safe or complete build contract for this repository. |
| build.sh | Do not import or execute as-is | It recursively removes the local `./chroot`, downloads a moving Arch bootstrap image, dynamically resolves a ChromiumOS kernel release branch, creates a temporary account with a fixed password and passwordless sudo, performs broad SDK/Portage source edits and package operations, and mounts/chroots filesystems. Its inputs and mutations are not sufficiently pinned or isolated for this fork's current build contract. |
| GPL-3.0 LICENSE | Preserve / legal review | Retain upstream license and notices for any copied or adapted covered material; this intake is not a complete file-level licensing review. |

## Compatibility boundary

The upstream project is a useful source of build-flow knowledge and potentially reusable, independently reviewed logic. It is not automatically the authority for this fork's board configuration, ChromeOS release lineage, browser artifacts, BDFS storage contracts, or release process.

The current downstream repository has a separate Reven-oriented builder and established release/qualification work. In particular:

- Keep ChromiumOS native `repo`, `cros_sdk`, Chromite, `setup_board`, Portage/eBuild, board sysroots, kernel, image and verified-boot semantics authoritative.
- Keep Chromium-Core browser source and artifacts separate from ChromiumOS-Core OS source and artifacts.
- Preserve R158 as the current Stage3 build baseline until a separately reviewed and qualified promotion changes it.
- Do not replace the existing builder with upstream `build.sh`, or transplant its shell mutations, merely to achieve source parity.
- BDFS remains a separately qualified storage/provenance layer; this upstream intake does not claim a BDFS runtime mount or build.

## Import policy and next steps

1. Resolve the upstream default branch to an immutable commit and retain the commit, file blob IDs, license, and source URLs in the intake record.
2. Inventory the complete upstream tree and history, then compare candidate changes against the downstream repository and open work.
3. Classify each candidate as direct import, adaptation, reference-only, already present, conflict, or rejected, with a reason and test plan.
4. Prefer small, isolated adaptations behind the existing build contract. Do not copy destructive bootstrap logic or execute upstream scripts during discovery.
5. Add offline tests and exact-head CI for each imported/adapted unit. Any live build validation must use a disposable, bounded runner with explicit resource and cleanup controls.
6. Keep upstream tracking separate from Chromium milestone/release promotion, board qualification, BDFS runtime qualification, signing, firmware, device operations and release publication.

## Current status

This is an initial documentation and provenance intake only. No upstream source code or build script has been copied, executed, merged, or promoted. No upstream branch was added as a writable remote, and no upstream repository was modified.
