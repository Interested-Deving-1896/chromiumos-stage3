# ChromiumOS Stage3 build status

> **The legacy build is disabled and must not be run.** Do not invoke `sudo ./build.sh`, `./build.sh`, or the old workflow. The legacy script is retained for read-only audit only.

## Current state

The repository does not yet contain an approved, reproducible ChromiumOS Stage3 build implementation. The legacy `build.sh` has known security and reproducibility defects, including fixed temporary-account credentials, passwordless sudo, disabled Portage sandbox protections, mutable bootstrap inputs, dynamically resolved source revisions, and broad chroot/host operations.

The GitHub Actions workflow `.github/workflows/build.yml` is a hard-disabled placeholder. Its job has an unconditional `if: ${{ false }}` condition and performs no checkout, build, artifact upload, or release. Do not attempt to re-enable it with repository variables or manual edits.

## Requirements for a replacement

A replacement build must be designed and reviewed before implementation or execution. At minimum it must:

1. Run in an ephemeral, isolated environment without granting repository-controlled scripts root on the runner.
2. Use a dedicated unprivileged build identity; eliminate fixed credentials and broad passwordless sudo.
3. Pin every source repository, manifest, toolchain, bootstrap image, package snapshot, and external artifact to immutable revisions and verified checksums/signatures.
4. Restore and test Portage sandbox protections; document every unavoidable exception.
5. Keep host mounts read-only where possible, constrain namespaces and capabilities, and make cleanup fail closed.
6. Produce provenance, dependency/license records, reproducibility evidence, and signed artifact attestations.
7. Keep kernel selection declarative until a ChromiumOS R144/reven adapter proves source, configuration, ABI, module, firmware, packaging, and board compatibility.
8. Pass verified-boot, signed A/B slot, rollback, recovery, and board validation before any bootable artifact is eligible for release.

## Safe checks

The inventory validation workflow performs static validation only. It may run `bash -n build.sh` to check shell syntax; this parses the script and does not execute it. No CI job is authorized to run the legacy build.

## Release status

There is currently no approved build or release procedure. Do not use any archive produced by an older workflow as a trusted artifact. Device flashing, partition changes, firmware changes, verified-boot policy changes, production signing-key access, enrollment changes, and update-service deployment are outside this repository's current authorization.
