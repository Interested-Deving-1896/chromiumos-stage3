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
2. ChromiumOS release process documentation: https://chromium.googlesource.com/chromiumos/docs/+/HEAD/releases.md
3. Selected manifest revision and all included manifests, local manifests, remotes, projects, paths and pinned revisions.
4. Chromium browser's independently qualified source manifest and complete DEPS dependency graph.
5. Existing Stage3 channel mapping: `integrations/chromiumos-neon-channel-matrix.json`. The Stable/Beta/Dev/Canary to Neon User/Testing/Developer/Unstable mapping is a Stage3 downstream policy, not an upstream Google ChromeOS guarantee.

The Chromium Dash branches page (https://chromiumdash.appspot.com/branches) is a read-only browser-side reference. Stage3 now has an on-demand/PR-triggered read-only intake of its documented `fetch_milestones` API, based on the request parameters and response fields used by Chromium build and ChromiumOS infra recipe clients. The snapshot is retained as a short-lived CI artifact, not committed as an OS release record. No scheduled polling is configured. The resulting Chromium branch refs remain browser metadata; they are not ChromiumOS manifest revisions or immutable commit pins.

## Release lifecycle

1. **Discover** candidate ChromiumOS release information from canonical release documentation and manifest refs. Mailing-list posts are supporting evidence, not authoritative OS release definitions.
2. **Resolve** the selected manifest revision and every project revision, including include/local-manifest closure. Record full source locks, Git object formats, hashes, remotes, paths, licenses and provenance.
3. **Compose** the browser/platform pair by consuming the Chromium engine's exact Chromium and DEPS lock. Validate browser, platform, ABI, toolchain, kernel, board and Portage compatibility.
4. **Build in isolation** only after source and execution gates are separately approved. Preserve ChromiumOS-native repo/Portage/board/sysroot/image tooling; Qt/QML/KDE remains the Stage3 product UI and does not replace native platform foundations.
5. **Qualify** reproducibility, tests, security, license obligations, SBOM, board behavior, boot, update, recovery and rollback. Store immutable snapshots and artifacts through BDFS with provenance and quarantine/qualification evidence.
6. **Promote** the same qualified artifact through Stage3 channels only after all required gates and human approval. A rebuild or source change creates a new artifact requiring qualification.

## Channels and release identity

The Stage3 channel lanes are Stable, Beta, Dev and Canary, with the current downstream Neon source mapping documented in `integrations/chromiumos-neon-channel-matrix.json`. These are independent downstream release trains. A channel label is metadata, not a compile-time switch. Promotion is same-artifact only; rebuilding for another lane requires a new source lock, build provenance and qualification.

No ChromiumOS Stage3 release version, branch, board target or channel is inferred in the initial contract. Those fields remain null/empty until supported by a reviewed OS-specific source record.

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

This increment establishes lifecycle policy, schemas, offline validation and tests. It does not claim a resolved OS release, a live Chromium Dash API integration, a complete ChromiumOS checkout, a successful build, board qualification or a production-ready update system.
