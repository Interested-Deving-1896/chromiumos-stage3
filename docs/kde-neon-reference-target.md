# KDE Neon reference target

ChromiumOS-stage3 uses KDE Neon Developer Edition Stable as its default host-side Qt 6/KDE 6 development, planning, templating and unprivileged test reference. The pinned machine-readable contract is [integrations/neon-reference.json](../integrations/neon-reference.json).

The reference implementation lives in [kde-neon-editions](https://github.com/Interested-Deving-1896/kde-neon-editions/tree/feat/chromiumos-stage3-reference-target), pinned at `a32c96bb4dc30e198d37d3d5dc06324a7b2f117c`. Neon Testing and User are regression lanes; Developer Unstable is the forward-compatibility lane.

Neon is a host environment and template source, not the ChromiumOS base image. ChromiumOS keeps authority over its manifest, boards, sysroots, GN/Ninja, Portage/eBuild, images, boot, recovery, verified boot and updates. BDFS remains authoritative for its Blended Unified Namespace and artifact qualification; KPort remains a downstream metadata/package adapter, not a Portage replacement.

No automatic builds, installs, device changes, firmware operations, enrollment, vboot signing, privileged runners or production secrets are enabled. Qt WebEngine must be paired with the exact Chromium snapshot and patchset for that release.
