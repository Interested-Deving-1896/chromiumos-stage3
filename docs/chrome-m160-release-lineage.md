# Chrome M160 release lineage and Stage3 qualification

## Decision

Record Chrome M160 as a separately qualified upstream line. Do **not** change the Stage3 default build baseline from R158 merely because the M160 branch exists or appears in the ChromeOS Flex Beta channel.

The attached Chromium-dev announcement (Daniel Yip, 2026-12-01) identifies:

| Component | Announced branch |
| --- | --- |
| Chromium | branch number `8195`, branched at main revision `1758256` |
| V8 | `16.0` |
| Skia | `m160` (`refs/heads/chrome/m160`) |
| WebRTC | `8195` |

The Chromium branch point maps to public main commit `94a14563e62852609a2d09e2b000dd859ae39996`. A public M160 tag `160.0.8195.4` records branch position `refs/branch-heads/8195@{#9}` and the same main revision. ChromeOS Flex Reven Beta was observed at browser `160.0.8195.17`, platform `16905.10.0`. The M160 release tag used for the DEPS pin is `160.0.8195.4`.

The `refs/branch-heads/8195` Chromium ref, `refs/branch-heads/16.0` V8 ref, Skia `refs/heads/chrome/m160` ref, and Reven board-overlay `refs/heads/release-R160-16905.B` ref are moving branch heads, not immutable identities. The lineage contract retains each recorded commit as the observed historical snapshot from the original audit; CI verifies that each exact commit object remains fetchable and separately verifies that the corresponding public branch ref exists. CI deliberately does not require any live branch tip to equal its historical snapshot, including Skia. These checks establish snapshot reproducibility and ref availability, not that a snapshot is the current tip or that the branch tips' ancestry has been fully traversed.

## ChromeOS release-line relationship

The corresponding ChromeOS release line is `release-R160-16905.B`, not a Chrome branch number. Public source observations establish:

- ChromiumOS manifest branch: `release-R160-16905.B`.
- Kernel branches include `release-R160-16905.B-chromeos-6.12` at `51a9520383a716f58b3e403af5d91541d8372fbe` and `release-R160-16905.B-chromeos-6.1` at `092e343fec37d335e58e1c0459a1678e3010e8ac`.
- The public WebRTC repository search did not return a matching `8195` release-branch ref. The Chromium M160 tag `160.0.8195.4` DEPS file nevertheless pins the actual WebRTC source to commit `af168e84bf68c2224eb4646cb142d0552276cf8e`; this commit is the reproducible dependency input, while `8195` remains the announcement's branch label rather than a fabricated WebRTC ref.

The public Reven board-overlay ref `refs/heads/release-R160-16905.B` exists; its recorded historical snapshot is commit `d5193999d9b073fbb85336280160a6aedabf55a0`, which CI fetches independently of the moving ref tip. Two reads of the same immutable Gitiles commit produced different compressed archive byte streams (13,566 and 13,550 bytes), so the `.tar.gz` SHA-256 is treated as a transport observation, not a stable content identity. The workflow computes and enforces a canonical SHA-256 over sorted file paths and file bytes: `7826bd9dbc4d7b0d5af4bf142da4e1b22ccdc03b1242ea37d6854208739bd909` (28,981 uncompressed file bytes across 43 regular files). It fails if the runtime digest differs from the pinned contract. It also verifies the exact DEPS-pinned WebRTC commit object `af168e84bf68c2224eb4646cb142d0552276cf8e` rather than requiring a standalone `8195` release branch.

The existing R158 stable baseline remains unchanged until the matching Reven overlay/release ref, manifest lock, toolchain and package set are verified, and the complete board build and qualification gates pass.

## Merge discipline

The announcement's M160 merge process is preserved as policy:

1. Land the CL on trunk/main and verify it works as intended.
2. Wait until it has shipped in Canary or Dev for at least 24 hours and check for unintended side effects.
3. Set the issue's `Merge-Request` field to `160`.
4. Land the release-branch change only after approval.

This repository records the process; it does not submit upstream CLs, set upstream issue fields, bypass approvals or perform upstream merges.

## Qualification gates

Before R160 can replace the R158 build baseline:

- Pin the exact public Reven R160 board-overlay commit and canonical file-content digest; the commit is pinned and canonical digest generation is now in CI. The DEPS-pinned WebRTC commit object is verified by the CI workflow.
- Resolve the exact manifest commit and all required kernel/toolchain refs.
- Verify the board's ebuilds, dependency closure, licenses and build environment.
- Build packages and a full image on a suitably provisioned ChromiumOS runner.
- Complete Incus/VM validation and physical-hardware validation separately.
- Preserve verified boot, signed-kernel, GPT/partition, A/B update, rollback and recovery semantics.

No recovery image or firmware binary is downloaded by this lineage record. No device, firmware, verified-boot key, release channel or production state is changed.

## References

- Chromium branch point/tag: https://chromium.googlesource.com/chromium/src/+/refs/tags/160.0.8195.4
- Chromium M160 DEPS (WebRTC commit pin): https://chromium.googlesource.com/chromium/src/+/refs/tags/160.0.8195.4/DEPS
- Skia M160 branch: https://skia.googlesource.com/skia/+/refs/heads/chrome/m160
- V8 16.0 branch: https://chromium.googlesource.com/v8/v8/+/refs/branch-heads/16.0
- ChromeOS Flex Reven Beta and platform version: https://cros.tech/flex/
- ChromeOS manifest refs: https://chromium.googlesource.com/chromiumos/manifest/+refs
- ChromeOS kernel R160 6.12 branch: https://chromium.googlesource.com/chromiumos/third_party/kernel/+/refs/heads/release-R160-16905.B-chromeos-6.12
- ChromeOS board-overlays refs: https://chromium.googlesource.com/chromiumos/overlays/board-overlays/+refs
