# ChromiumOS Stage3 Reven board-overlay import

## Decision

Use a hybrid intake and reconciliation pipeline, not a blind merge of two unrelated source trees.

1. Authoritative board source: the public ChromiumOS overlay-reven directory in chromiumos/overlays/board-overlays.
2. Official release metadata: ChromiumDash's public fetch_serving_builds response using the **ChromeOS Flex** device category, scoped to the reven board. The generic `ChromeOS` category does not include the Flex `reven` board, so the category is explicit in the source contract. This is release/build metadata; it is not an alternate overlay repository.
3. Compatibility reference: sebanc/brunch and the latest release metadata from sebanc/brunch-unstable. Brunch is a downstream framework for generic x86_64 ChromeOS images, not the canonical Reven board overlay.

The import stores an immutable official overlay commit and archive SHA-256. Brunch files are never copied into the official overlay. Instead, the pipeline compares the Chrome browser milestone (from each serving record's `chromeVersion`) with the Brunch release milestone, while retaining the separate ChromeOS platform `version` for each model/channel and emits a reviewable reconciliation report. A mismatch stops promotion and requests review; it must not silently downgrade the board or substitute a Brunch framework archive for the overlay.

## Current upstream observations

The live source check is intentionally performed by the workflow, not baked into this document. The initial investigation found Brunch unstable release r158-unstable-20261209 (published 2026-12-09), while ChromiumOS public overlay and serving-build sources have their own independent cadence. The current official board overlay is on the main ref of the ChromiumOS board-overlays Gitiles repository. Treat every newly fetched commit, serving version and Brunch release as a fresh observation with its own timestamp and digest.

The official Reven overlay describes the board as an amd64 board for generic PC hardware and the public part of ChromeOS Flex. It is intended for real hardware rather than VM-only tests. The import therefore does not infer hardware qualification from a successful metadata fetch.

## Pipeline

scripts/import-reven-overlay.py performs read-only acquisition:

- Resolve the immutable refs/heads/main commit from the official board-overlays Git repository.
- Download only the overlay-reven source archive at that commit, enforce a bounded response size, reject unsafe archive paths, and validate required board contract files (README.md, toolchain.conf, profiles/repo_name, and metadata/layout.conf).
- Query ChromiumDash for current serving-build metadata, handle keyed and list-shaped payloads, and retain model/channel context on parseable version records rather than guessing a single model/channel.
- Query the GitHub Releases API for the latest Brunch unstable release metadata and its published SHA-256 digest. The large Brunch release asset itself is not downloaded.
- Emit intake-report.json and overlay-reven.tar.gz as CI artifacts. The report records the source commit, archive checksum, model/channel-specific Chrome browser milestones and ChromeOS platform versions, Brunch tag/milestone and reconciliation verdict. It derives the Stable release branch from the Stable Chrome milestone plus the platform build train, then resolves matching refs in the public kernel, manifest, and board-overlays repositories. This verifies the source branch consumed by `build.sh` without starting a build. It also includes bounded ChromiumDash payload diagnostics (top-level keys and a 4 KiB preview) to make schema drift inspectable without exposing an unbounded response. Transient HTTP 429/5xx responses receive bounded retries. Public GitHub release/commit metadata requests use the workflow's short-lived, read-only `GITHUB_TOKEN` to avoid unauthenticated API rate limits; the token is not written to the report or artifacts.

The first implementation is report-only. It does not write upstream sources into the repository, commit generated snapshots, or change the Stage3 build input. A later promotion step can consume a reviewed report and pinned archive after source, licensing, dependency and board-build checks pass.

## Validation and release gates

The offline unit tests cover source-version extraction, case-insensitive board selection, the current upstream Reven overlay layout (`README.md`, `toolchain.conf`, `profiles/base/parent`, and `metadata/layout.conf`), and release-drift fail-closed behavior. The importer does not require the legacy `profiles/repo_name` marker, which is absent from the current upstream Reven tree. The workflow runs those tests and then performs live read-only intake on pull requests and pushes to this feature branch.

A successful intake requires the official overlay archive, a parseable Reven serving-build record, and Brunch metadata to be retrievable; a source-unavailable result is emitted as a failed workflow with its diagnostic report. A successful intake proves only that the public metadata and overlay archive were retrievable and structurally inspectable. It does not prove that reven packages compile, that the ChromeOS image boots, or that graphics, audio, networking, suspend/resume, TPM, verified boot, recovery, updates or physical hardware work.

Required before promotion:

- Review the official overlay diff from the last accepted immutable commit.
- Review Brunch release notes and compatibility implications; do not merge its framework files.
- Resolve channel/model-specific ChromiumOS serving versions and the correct paired Chrome browser milestone and distinct ChromeOS platform build version.
- Verify source licenses, package dependencies, board toolchain and manifest lock.
- Run ChromiumOS-native setup_board, package build, image build and board-specific test suites in an appropriately provisioned runner.
- Complete VM and physical-hardware qualification separately.
- Preserve ChromiumOS signed-kernel, verified-boot, partition, A/B update, rollback and recovery semantics.

No device flashing, firmware changes, verified-boot signing, production release, or channel promotion is part of this workflow.
