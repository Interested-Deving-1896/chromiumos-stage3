# ChromiumOS Stage3 Release Lifecycle Engine

## Purpose and separation of authority

This engine governs **ChromiumOS Stage3 operating-system releases**. It is a peer of, not a mode inside, the Chromium Release Lifecycle Engine.

- ChromiumOS release identity comes from the selected ChromiumOS `repo` manifest, its fully resolved project graph, ChromiumOS release policy, board overlays, Portage/eBuild package graph, kernel, toolchain and board-specific qualification.
- Chromium browser identity comes from the Chromium Release Lifecycle Engine: Chromium source revision and exact `DEPS` closure. The OS engine consumes that qualified browser lock as one dependency.
- A Chrome milestone such as M160 is not a ChromiumOS version, branch, channel cut or board release. The supplied M160 email is evidence about Chrome M160 only.
- Chromium Dash's branches page describes Chromium browser branch and merge eligibility. It is not the ChromiumOS manifest, branch registry or OS release authority.
- The Chromium-dev group is a browser development announcement/discussion source. It can surface evidence and change notices, but cannot override a manifest, release policy or Stage3 gate.

## Authoritative source inputs

1. ChromiumOS manifest: https://chromium.googlesource.com/chromiumos/manifest
2. [ChromeOS Releases](https://www.chromium.org/chromium-os/developer-library/reference/release/releases/), now hosted in the ChromeOS Developer Library (the older `chromiumos/docs/releases.md` URL is a migration stub).
3. [ChromiumOS branch guide](https://www.chromium.org/chromium-os/developer-library/guides/development/work-on-branch/) for release branch names, repo checkout and merge approval.
4. [Life of a ChromeOS commit](https://www.chromium.org/chromium-os/developer-library/reference/development/cros-commit-pipeline/) for review, dry-run, Commit-Queue, board hardware tests, post-submit and release Canary builders.
5. [Local and remote source tree layout](https://www.chromium.org/chromium-os/developer-library/reference/development/source-layout/) for manifest, project, overlay and branch organization.
6. Selected manifest revision and all included manifests, local manifests, remotes, projects, paths and pinned revisions.
7. Chromium browser's independently qualified source manifest and complete DEPS dependency graph.
8. Existing Stage3 channel mapping: `integrations/chromiumos-neon-channel-matrix.json`. The Stable/Beta/Dev/Canary to Neon User/Testing/Developer/Unstable mapping is a Stage3 downstream policy, not an upstream Google ChromeOS guarantee.

The Chromium Dash branches page (https://chromiumdash.appspot.com/branches) is a read-only browser-side reference. Stage3 now has an on-demand/PR-triggered read-only intake of its documented `fetch_milestones` API, based on the request parameters and response fields used by Chromium build and ChromiumOS infra recipe clients. The snapshot is retained as a short-lived CI artifact, not committed as an OS release record. No scheduled polling is configured. The resulting Chromium branch refs remain browser metadata; they are not ChromiumOS manifest revisions or immutable commit pins.

## Upstream ChromeOS release model versus Stage3 policy

The current ChromeOS Developer Library describes a newer cadence than the historical four-week-only cycle: from M153 onward, ChromeOS branches every two weeks alongside Chrome Browser, with Dev and Beta phases; Stable promotion follows a four-week cadence and only even-numbered milestones are promoted to Stable, with weekly critical/security respins. LTS releases occur every 12 milestones, and LTC is the stabilization track preceding LTS. The same documentation describes Stable, Beta, Dev and Canary, plus LTS/LTC support tracks.

ChromeOS platform version and Chrome browser version are separate values. ChromeOS versioning uses `[Milestone.]<TIP_BUILD>.<BRANCH_BUILD>.<BRANCH_BRANCH_BUILD>`; the same Chrome milestone can appear across multiple subsequent ChromeOS platform releases. Therefore the engine stores the platform version, Chrome browser version and Chrome milestone in separate fields. A Chrome M160 announcement cannot populate the OS version.

For ChromiumOS release branches, the branch guide documents `release-R<milestone>-<OS major version>.B` as a typical pattern; the manifest and each project's actual refs remain authoritative. Release-branch merge approval belongs to the ChromeOS TPM, while project-specific factory/stabilize branches use the kernel/firmware lead or SIE. The ChromeOS commit pipeline includes review, CQ dry-run, full CQ compile/unit/hardware tests, post-submit builders and release Canary builders across all boards.

These upstream rules are recorded as **reference policy**, not automatically imposed as Stage3's own cadence. Stage3 currently defines four downstream channels through its Neon matrix. LTS/LTC are represented in the contract, but no Stage3 LTS/LTC channel mapping is configured. Any adoption requires an explicit downstream decision and its own qualification plan.

## Release lifecycle

1. **Discover** candidate ChromiumOS release information from canonical release documentation and manifest refs. Mailing-list posts are supporting evidence, not authoritative OS release definitions.
2. **Resolve** the selected manifest revision and every project revision, including include/local-manifest closure. Record full source locks, Git object formats, hashes, remotes, paths, licenses and provenance.
3. **Compose** the browser/platform pair by consuming the Chromium engine's exact Chromium and DEPS lock. Validate browser, platform, ABI, toolchain, kernel, board and Portage compatibility.
4. **Build in isolation** only after source and execution gates are separately approved. Preserve ChromiumOS-native repo/Portage/board/sysroot/image tooling; Qt/QML/KDE remains the Stage3 product UI and does not replace native platform foundations.
5. **Qualify** reproducibility, tests, security, license obligations, SBOM, board behavior, boot, update, recovery and rollback. Preserve upstream-style CQ dry-run, full CQ compile/unit/hardware, post-submit and release-Canary evidence where available; Stage3 does not claim access to Google's internal CQ or board labs. Store immutable snapshots and artifacts through BDFS with provenance and quarantine/qualification evidence.
6. **Promote** the same qualified artifact through Stage3 channels only after all required gates and human approval. A rebuild or source change creates a new artifact requiring qualification.

## Channels and release identity

The Stage3 channel lanes are Stable, Beta, Dev and Canary, with the current downstream Neon source mapping documented in `integrations/chromiumos-neon-channel-matrix.json`. These are independent downstream release trains. A channel label is metadata, not a compile-time switch. Promotion is same-artifact only; rebuilding for another lane requires a new source lock, build provenance and qualification.

No ChromiumOS Stage3 release version, platform version, paired Chrome browser version/milestone, branch, board target or channel is inferred in the initial contract. Those fields remain null/empty until supported by a reviewed OS-specific source record.

## How the two lifecycle engines interact

```text
Chromium Release Lifecycle Engine
  Chromium source manifest + DEPS
  branch/milestone + V8/Skia/WebRTC exact locks
                  |
                  v
        qualified browser dependency
                  |
                  v
ChromiumOS Release Lifecycle Engine
  ChromiumOS manifest + project graph
  Portage + toolchain + kernel + board
  image/update/recovery + channel qualification
                  |
                  v
          BDFS provenance + SBOM
                  |
                  v
       human-approved Stage3 promotion
```

The Chromium browser's branch dashboard and merge-request policy govern browser cherry-picks only. The current Chromium merge process is main-first, requires release-manager/automation review for release-branch merges, uses branch-specific eligibility criteria, and permits landing only after approval. Canary exposure and the documented soak are evidence inputs; Stage3 records them but must not impersonate Chromium release managers or submit/land Chromium merges.

## Safety defaults and current implementation limits

The machine-readable contract and validator intentionally keep source checkout, build execution, package installation, device mutation, firmware operations, verified-boot signing, production keys and release publication disabled. No automated channel promotion, update rollout or firmware flash is enabled.

This increment establishes lifecycle policy, schemas, offline validation and tests. It does not claim a resolved OS release, automated ingestion of a ChromiumOS release feed, a complete ChromiumOS checkout, a successful build, board qualification or a production-ready update system. Chromium Dash API intake is browser-side and does not stand in for an OS release feed.
