# Chromium release-branch lifecycle

## Why this exists

Chromium release-branch announcements arrive as mailing-list email. This contract turns each reviewed announcement into a versioned Stage3 release record, so branch identifiers and component alignment do not remain trapped in an inbox.

The initial record is [M160](../integrations/chromium-release-branch-lifecycle.json), transcribed from the supplied email dated 2026-12-01. It records Chrome milestone 160, Chromium branch number 8195, Chromium branch-point revision 1758256, V8 branch 16.0, Skia branch m160 and WebRTC branch 8195.

## What the email's merge process means

For a change intended for M160, the announcement instructs contributors to:

1. Land the change on trunk/main and verify it works as intended.
2. Wait until the change has been in a Canary or Dev release for at least 24 hours; verify there are no unintended side effects.
3. Set the issue's `Merge-Request` field to the requested milestone (for this record, `160`).
4. Land the change only after approval.

This is a release-team workflow, not permission for Stage3 automation to cherry-pick or merge. The integration records the procedure and enforces the 24-hour and approval policy as metadata; it does not claim to observe Canary/Dev exposure or issue approval automatically.

## Stage3 source and component boundaries

- Chromium's selected source manifest and pinned `DEPS` graph remain the source of truth for Chromium and its V8/Skia/WebRTC dependencies.
- The email's component branch labels are alignment metadata, not immutable source pins. A branch label alone does not identify an exact commit.
- Before a build, FSA must resolve and record exact source commits, manifest/DEPS state, provenance and fork drift. BDFS may store immutable source/artifact snapshots with SBOM and qualification evidence; it must not treat a digest alone as trust.
- ChromiumOS continues to use its own repo manifest, platform components, kernel, board, firmware, verified-boot, recovery and update authorities. A Chrome browser milestone does not define an OS release.
- Qt/QML/KDE Union remains the Stage3 product UI. Blink/V8 and Chromium's Skia/cc/Viz/WebRTC stack retain their respective browser/web-platform and media/rendering roles.

## Repeatable intake for future emails

For every new announcement, add a separate release record with the subject/date/source evidence, milestone, branch number, Chromium branch-point revision and all component branch labels. Review the transcription against the original email, then resolve exact commit identities from canonical upstream sources before allowing a build or source promotion. Conflicts, missing component values, or ambiguous milestone mappings must block qualification.

Mailbox parsing, public archive scraping and scheduled branch discovery are deliberately not enabled by this first slice. No Gmail credentials are copied into Stage3. A later automation can be added only with an explicit, supported source interface and a reviewable evidence trail.

## Validation and limits

Run:

```bash
python scripts/validate-chromium-release-branch-lifecycle.py
python -m unittest discover -s tests -p 'test_chromium_release_branch_lifecycle.py' -v
```

The validator checks record completeness and safety invariants. It does not fetch Chromium sources, resolve refs, verify a build, inspect Canary/Dev exposure, update issue fields, or perform a merge. No browser/OS build, package installation, device mutation, firmware operation or release signing is performed by this integration.
