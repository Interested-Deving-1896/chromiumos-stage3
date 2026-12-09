# FSA Chromium source discovery and mirror refresh

Assimilate the FSA list-chromium-repos.yml and shallow-reclone-chromium.yml workflows as shared source-management capabilities for two separate Stage3 targets.

- **Chromium Browser:** Chromium checkout, DEPS dependencies, browser forks and mirrors.
- **ChromiumOS:** selected repo manifest, overlays, platform2, kernel and board/device projects.

Canonical source authority remains with upstream Chromium and ChromiumOS/ChromeOS source systems. The GitLab group inventory is a discovery provider, not a complete source manifest or DEPS graph.

## Existing FSA workflow behavior

The list workflow runs scripts/list-chromium-gl-repos.py. It paginates the GitLab group openos-project/chromium_browser-os_deving including subgroups, requests statistics and prints project IDs, sizes and paths. It is read-only, but group-scoped.

The shallow-reclone workflow runs scripts/shallow-reclone-gl.sh. It uses a fixed project-ID list, clones each default branch at a requested depth, force-pushes the shallow history back to that branch, then requests GitLab housekeeping. This rewrites branch history and can discard commits outside the selected depth. Its dry-run only reports planned actions; it does not verify mirror provenance, branch protection, unique patches, downstream consumers or recoverability.

## Stage3 policy

FSA inventory is read-only, paginated and records completeness. Browser and ChromiumOS inventories remain distinct; shared dependencies are explicit graph edges. Chromium Browser follows the Chromium source checkout and DEPS graph. ChromiumOS follows its selected repo manifest and pinned project revisions.

BDFS may retain immutable inventory snapshots, source locks, provenance, SBOMs and artifacts, but discovery never promotes untrusted data. FSA refreshes are reviewable PRs; source refs are not rewritten automatically.

Shallow reclone is disabled for both profiles. A future rewrite requires separate approval for each project after confirming exact project ID/path, canonical upstream, mirror direction, last sync, unique patches, consumers, branch protection, backup/recovery and selected depth. Never rewrite canonical source repositories or projects of unknown provenance.

Stage3 CI has no GitLab credentials. No force-push, branch deletion, history rewrite, source promotion, package installation, build, device mutation, firmware flash or verified-boot signing is authorized by this contract.

## Live GitLab inventory snapshot

A read-only GitLab connector inventory was collected on 2026-12-09 from group ID 130505615, including subgroups and excluding shared projects. GitLab reported 380 projects across four pages; all four pages were retrieved. Targeted searches returned 21 matches for chromium, 3 for chromiumos, 19 for chrome, 1 for platform2, 8 for kernel and 1 for vanadium (search sets overlap). Selected candidates and their exact GitLab paths, default branches, import URLs, commit counts and repository sizes are recorded in the machine-readable contract.

The inventory confirms that project naming alone is insufficient to establish canonical authority. For example, project 81774450 is imported from ArthurSonzogni/chromiumos-platform2, not from the ChromiumOS canonical manifest source. It remains a third-party import candidate. GitLab group defaults show branch protection level 2, push access level 40 (Maintainer) and force-push disabled; individual project branch protections still require inspection before any proposed write.

## Browser and platform qualification

Browser qualification requires Chromium build/test and browser security gates. ChromiumOS qualification requires manifest/sysroot/board/image and platform security/recovery gates. This contract adds policy metadata and CI validation only; it does not call GitLab, enumerate live projects, clone, build or run either FSA workflow.
