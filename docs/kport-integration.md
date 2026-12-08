# KPort integration with ChromiumOS-stage3

## Role

[KPort](https://github.com/Interested-Deving-1896/KPort) is an original Portage-inspired KDE Neon package repository using Pacstall, package metadata/USE-flag concepts and CPU/GPU/NPU hardware compatibility layers. Stage3 records the inspected KPort main-branch revision `8176067953a441e5641e97cd18c92344105caea4` as an immutable reference, not as a vendored or trusted runtime dependency.

The machine-readable integration contract is [`integrations/kport.json`](../integrations/kport.json).

## Responsibility boundaries

- **ChromiumOS-stage3** owns ChromiumOS-specific source/build/board integration and emits reviewed source and artifact descriptors.
- **BDFS** owns source qualification, reproducible ingestion, content-addressed artifacts, integrity, provenance and filesystem/root-tree operations.
- **KPort** is a downstream consumer of verified compatible artifacts and owns its supported package-target logic, including KDE Neon/Pacstall.
- **KDE source engines** may present KPort package and hardware-compatibility metadata in a KDE developer interface after the relevant schemas are qualified.

KPort must not become a second ChromiumOS image builder. Its Pacstall package model must not replace ChromiumOS Portage/eBuild, and Pacstall packages must not be installed into the ChromiumOS system root merely because a source or package is visible to the KDE control-plane.

## Initial scope

- Pin KPort source identity and license metadata.
- Expose package/dependency and hardware-compatibility information read-only.
- Define a versioned, typed artifact-consumption contract with BDFS provenance.
- Design an optional downstream KDE Neon package adapter.
- Keep all KPort scripts, workflows and package builds disabled until a dedicated source/license/dependency audit and isolated CI contract exist.

## Exclusions and safety

No KPort source is cloned or executed by Stage3 discovery. No Pacstall install, ChromiumOS image build, Portage replacement, kernel/firmware/partition mutation, device flashing, enrollment, vboot signing or production-key access is enabled. Unverified source/artifacts remain quarantined.

KPort's own CI secrets and workflows are not imported or reused by ChromiumOS-stage3. Any future integration must use repository-scoped credentials and narrowly scoped permissions, with no cross-repository secret sharing.


## Bidirectional BDFS integration

Stage3's BDFS engine targets the **BDFS Blended Unified Namespace**; it does not establish a parallel ChromiumOS namespace. The versioned contract is [`integrations/bdfs.json`](../integrations/bdfs.json), with record schemas under [`schemas/bdfs/`](../schemas/bdfs/).

- **Stage3 → BDFS:** submit immutable source snapshots and reviewed artifact/rootfs candidates.
- **BDFS → Stage3:** return qualification decisions, content-addressed artifact descriptors and provenance references.
- **KPort → BDFS/Stage3:** return package/dependency, USE-flag, hardware compatibility and target requirement metadata; BDFS revalidates these records before trust or namespace use.
- **BDFS → KPort:** provide verified artifact descriptors for downstream supported package targets.

KPort cannot write BDFS namespace objects, promote quarantined artifacts or alter source provenance. ChromiumOS Portage/eBuild and boot/release authority remain unchanged. This is currently a validated contract and fixture suite, not a live API connection or real artifact transfer.
