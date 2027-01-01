# Chrome M161 release lineage and Stage3 qualification

## Announcement coordinates

The uploaded Chromium-dev announcement from Srinivas Sista, dated 2026-12-15, states that Chrome M161 has branched and supplies these coordinates:

| Component | Announced value |
| --- | --- |
| Chromium branch number | `8219` |
| Chromium main branch-point revision | `1772400` |
| V8 branch | `16.1` |
| Skia branch | `m161` |
| WebRTC branch | `8219` |
| Merge milestone | `Merge-Request:161` |

The public Chromium M161 tag `161.0.8219.8` was observed at commit `4bbea1c12f30a8d2b5e7b16b6c23f350e8518777`, with branch position `refs/branch-heads/8219@{#30}`. Its branch metadata records the same main branch point `31a9cd53ecb2bf9c61e55562f011d87acd78abf3` at main revision `1772400`.

The live ChromiumDash M161 record confirms the announcement's Chromium branch, main branch position/hash, V8 branch, Skia branch and WebRTC branch. It marks M161 active in beta and reports merge phase `medium_priority`. Its Skia commit snapshot is `0bcd40cafd14875fc46fa4ed788d48b28dd8e1ea`. The email's WebRTC value remains an announced branch label; this record does not invent a standalone WebRTC commit pin.

## ChromiumDash integration

The source of truth for the active branch dashboard is [Chromium Dash — Branches](https://chromiumdash.appspot.com/branches). The machine-readable milestone endpoint is [fetch_milestones](https://chromiumdash.appspot.com/fetch_milestones).

The M161 validation workflow:
- Retrieves the current ChromiumDash milestone list.
- Selects milestone 161 and checks its Chromium branch number, main branch point, V8 branch, Skia branch and WebRTC branch against the uploaded announcement.
- Verifies the Chromium branch-head, V8 branch-head and Skia M161 branch exist in their public Gitiles repositories.
- Keeps the WebRTC announcement label as source data without inventing a standalone branch or commit.
- Runs offline contract tests.

## Merge discipline from the announcement

To merge a CL into Chrome M161, the email specifies:

1. Land the CL on trunk/main and verify that it works as intended.
2. Wait until it appears in a Canary or Dev release for at least 24 hours, and verify there are no unintended side effects.
3. Update the issue's `Merge-Request` field with `Merge-Request:161`.
4. Land the change only after approval.

This repository records the process. It does not submit upstream CLs, alter Chromium issue metadata, bypass release-manager approval or perform upstream merges.

## ChromiumOS / Stage3 qualification

M161 is a Chromium browser milestone, not a ChromeOS platform release number. The uploaded email does not identify a ChromeOS Flex Reven platform version, manifest branch, kernel branch, board-overlay ref or image qualification result.

Therefore:
- R158 remains the Stage3 default build baseline.
- M161 is recorded as upstream browser release lineage only.
- No M161 ChromeOS release branch or Reven overlay is guessed from the Chromium branch number.
- A matching ChromeOS platform line must be discovered from authoritative ChromeOS/ChromiumDash sources and then independently pinned and tested.
- Promotion requires manifest, board-overlay, toolchain and package verification, a complete image build, and separate Incus/VM and physical-board qualification.

No recovery image, firmware binary, device, verified-boot key, release channel or production state is modified by this lineage record.
