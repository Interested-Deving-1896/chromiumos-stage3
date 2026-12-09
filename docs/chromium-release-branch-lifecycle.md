# Chromium release-branch lifecycle

## Why this exists

Chromium release-branch announcements arrive as mailing-list email. This contract turns each reviewed announcement into a versioned Stage3 release record, so branch identifiers and component alignment do not remain trapped in an inbox.

The initial record is [M160](../integrations/chromium-release-branch-lifecycle.json), transcribed from the supplied email dated 2026-12-01. It records Chrome milestone 160, Chromium branch number 8195, Chromium branch-point revision 1758256, V8 branch 16.0, Skia branch m160 and WebRTC branch 8195. The same announcement is publicly available in the [Chromium-dev M160 thread](https://groups.google.com/a/chromium.org/g/chromium-dev/c/UNmGWw0kkjM).

## Upstream sources consumed

- [Chromium Dash branches](https://chromiumdash.appspot.com/branches): read-only source for active Chromium browser branch identities and merge eligibility/phase. It is not a ChromiumOS branch or OS release authority.
- [Chromium merge request process on main](https://chromium.googlesource.com/chromium/src.git/+/refs/heads/main/docs/process/merge_request.md) and the supplied [master-ref path](https://chromium.googlesource.com/chromium/src.git/+/master/docs/process/merge_request.md): moving branch references to the same process document; main is the explicit current branch reference used for this integration. This is the procedural authority over abbreviated announcement text when the two differ.
- [Chromium-dev group](https://groups.google.com/a/chromium.org/g/chromium-dev): announcement and discussion discovery source. A post is evidence, not a replacement for current process documentation.
- [M160 branch announcement](https://groups.google.com/a/chromium.org/g/chromium-dev/c/UNmGWw0kkjM), also addressed by the supplied [message-ID URL](https://groups.google.com/a/chromium.org/d/msgid/chromium-dev/CAMwPyMKHnjLDGAj-Pk1cd6df95uNX_kfSnT-XSxwe5M8gZPCnw%40mail.gmail.com): evidence for the M160 branch number/revision/component labels and the announcement's four-step summary.

The branch page is backed by the documented read-only `fetch_milestones` endpoint. Chromium's build recipes and ChromiumOS infra recipes use the endpoint with `num`, `only_branched` and `only_active` parameters, and consume fields including `milestone`, `chromium_branch`, `schedule_phase` and (in some consumers) `schedule_active`. See the [Chromium build API client](https://chromium.googlesource.com/chromium/tools/build/+/HEAD/recipes/recipe_modules/chromiumdash/api.py) and [ChromiumOS schedule API client](https://chromium.googlesource.com/chromiumos/infra/recipes/+/main/recipe_modules/cros_schedule/api.py).

The first live Stage3 intake (2026-12-09 19:31:53 UTC) corroborated the email's M160 branch number: milestone 160, branch 8195, ref `refs/branch-heads/8195`, active, phase `stable_cut`. The same snapshot returned M159/8154 (`stable`), M156/8078 (`extended`) and M150/7871 (`extended`). This observation is recorded in the M160 release JSON with its payload SHA-256 and workflow evidence link. These are time-stamped branch-phase facts, not commit hashes or immutable source pins.

Stage3 now includes a read-only intake script, strict normalized snapshot schema, fixture tests and a GitHub Actions workflow. The workflow fetches the active branched milestones during PR validation and on manual dispatch, then uploads a short-retention JSON artifact. It has no scheduled trigger and does not commit fetched metadata. The parser rejects malformed payloads, missing branch identifiers, duplicate milestones/branch numbers and inconsistent refs. A branch number maps to a Git ref name (`refs/branch-heads/<number>`); it is not a commit SHA. Exact source commit resolution and verification remain a separate gate.

## What the M160 email's merge process means

For a change intended for M160, the announcement instructs contributors to:

1. Land the change on trunk/main and verify it works as intended.
2. Wait until the change has been in a Canary or Dev release for at least 24 hours; verify there are no unintended side effects.
3. Set the issue's `Merge-Request` field to the requested milestone (for this record, `160`).
4. Land the change only after approval.

The current upstream [Merge Request Process](https://chromium.googlesource.com/chromium/src.git/+/refs/heads/main/docs/process/merge_request.md) adds important operational detail: release-branch merges require release-manager or delegated review; branch-phase criteria tighten as the stable date approaches; issue metadata and the merge-request issue must be completed; review is initiated through the documented merges workflow; and landing is permitted only after the appropriate `Approved-###` state. The document also describes merge monitoring, security triage and the permitted Gerrit/git cherry-pick paths. The announcement's four steps are therefore a concise M160 notice, not a complete replacement for the current process document.

This is a Chromium release-team workflow, not permission for Stage3 automation to cherry-pick or merge. The integration records the procedure and policy metadata; it does not claim to observe Canary/Dev exposure, issue approval, or upstream merge-request state automatically.

## Stage3 source and component boundaries

- Chromium's selected source manifest and pinned `DEPS` graph remain the source of truth for Chromium and its V8/Skia/WebRTC dependencies.
- The email's component branch labels are alignment metadata, not immutable source pins. A branch label alone does not identify an exact commit.
- Before a build, FSA must resolve and record exact source commits, manifest/DEPS state, provenance and fork drift. BDFS may store immutable source/artifact snapshots with SBOM and qualification evidence; it must not treat a digest alone as trust.
- ChromiumOS has a separate release lifecycle engine and continues to use its own repo manifest, platform components, kernel, board, firmware, verified-boot, recovery and update authorities. A Chrome browser milestone does not define an OS release.
- Qt/QML/KDE Union remains the Stage3 product UI. Blink/V8 and Chromium's Skia/cc/Viz/WebRTC stack retain their respective browser/web-platform and media/rendering roles.

## Repeatable intake for future emails

For every new announcement, add a separate release record with the subject/date/source evidence, milestone, branch number, Chromium branch-point revision and all component branch labels. Review the transcription against the original email, then resolve exact commit identities from canonical upstream sources before allowing a build or source promotion. Conflicts, missing component values, or ambiguous milestone mappings must block qualification.

The public group is used for discovery and human-reviewed evidence only. Gmail mailbox parsing, credential access, public archive scraping and scheduled branch discovery are not enabled. A later automation can be added only with an explicit, supported source interface, verified response schema and a reviewable evidence trail.

## Validation and limits

Run:

```bash
python scripts/validate-chromium-release-branch-lifecycle.py
python -m unittest discover -s tests -p 'test_chromium_release_branch_lifecycle.py' -v
```

The validator checks record completeness and safety invariants. It does not fetch Chromium sources, resolve refs, verify a build, inspect Canary/Dev exposure, update issue fields, or perform a merge. No browser/OS build, package installation, device mutation, firmware operation or release signing is performed by this integration.
