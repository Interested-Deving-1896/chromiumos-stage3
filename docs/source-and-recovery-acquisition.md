# ChromiumOS and Chromium source acquisition; recovery artifact import

## Purpose

Stage3 needs a repeatable way to discover current public ChromiumOS and Chromium source revisions and to import recovery artifacts for supported devices. This document defines the acquisition contract and trust boundaries. The checked-in catalogue is policy/configuration, not a claim that full source trees or recovery binaries have already been downloaded.

## Source discovery and synchronization

Use the public ChromiumOS manifest as the source-of-truth entry point:

- Manifest: https://chromium.googlesource.com/chromiumos/manifest
- Git host: https://chromium.googlesource.com/
- Chromium browser source: https://chromium.googlesource.com/chromium/src

ChromiumOS uses the `repo` tool to initialize and synchronize a multi-repository checkout from its manifest. The manifest determines project URLs, paths and revisions; do not replace this with a guessed list of Git repositories. Chromium source is also a multi-dependency checkout: preserve its DEPS/depot_tools dependency resolution and record the resulting immutable revisions.

The acquisition engine should expose separate operations:

1. **Discover** current public manifest refs and Chromium refs; record observed branch/tag/commit and observation time.
2. **Resolve** a selected channel/branch to an immutable manifest commit and project revision set.
3. **Fetch** source into a disposable, unprivileged workspace using the official repo/Git tooling.
4. **Verify** every fetched project against the resolved manifest and record URLs, commits, object IDs, hashes and tool versions.
5. **Promote** only an explicitly selected, validated snapshot into the Stage3 source cache. Never mutate a build's already-pinned inputs in place.

A scheduled discovery may report newer upstream revisions, but must not silently advance release pins or trigger a production build. Keep ChromiumOS and Chromium Browser snapshots independently selectable and record their compatibility relationship.

## Recovery artifact acquisition

Support an import interface for:

- Official ChromiumOS recovery images and recovery component binaries.
- OEM/device-specific ChromeOS recovery images and binaries, where publicly and lawfully obtainable.
- Operator-supplied recovery files imported from local storage.

Recovery acquisition is deliberately separate from source synchronization. Do not assume that every OEM recovery artifact has a stable public API, direct-download URL, redistribution grant, or cryptographic signature. Do not scrape authenticated/internal services or bypass access controls. Prefer official Google recovery distribution mechanisms and OEM-published sources; preserve source URL, publisher, retrieval time, device/board/model, channel, version, original filename, byte size, SHA-256, and any available signature/certificate verification result.

An image is **untrusted/quarantined** until provenance, integrity, compatibility, license/redistribution terms and archive structure have been reviewed. A checksum proves byte identity, not publisher authenticity. A successful download is not a trust decision.

## Import and storage contract

- Preserve the original bytes; never rewrite or repack the source artifact during intake.
- Store metadata sidecars and a content-addressed SHA-256 identity.
- Reject path traversal, symlinks escaping the extraction root, device nodes, oversized archives, decompression bombs and unexpected nested archives.
- Inspect archive contents in a sandbox with no host mounts, credentials, privileged device access or network access.
- Keep OEM and Google artifacts clearly attributed; never relabel a third-party image as official Google media.
- Track license/redistribution status independently from technical verification.
- Keep recovery images and firmware binaries out of normal Stage3 build inputs until explicitly approved for a named board/model and use case.

## Security and device safety

This engine is acquisition/import only. It must never flash devices, write firmware, alter GPT/GBB/VPD/crossystem state, disable rootfs verification, change enrollment, extract or use signing keys, or modify production update/recovery policy. Recovery modification tools such as the quarantined RecoMod inventory entry are not dependencies of this engine.

No production-device or firmware operation is authorized by this feature. Any later flashing, recovery boot, firmware update, or partition operation requires a separate device-specific design, explicit operator confirmation, and independent safety review.

## Current implementation status

The source endpoints and artifact classes are catalogued in `integrations/source-acquisition.json`. CI validates this catalogue. The source fetch utility is `scripts/acquire-current-sources.py`; it uses the official ChromiumOS manifest with `repo` and Chromium's `fetch`/`gclient` tools, resolves a pinned manifest, records Chromium's commit and dependency revisions, and does not promote sources into a build. It requires those tools to be installed and performs a large network sync when explicitly run:\n\n```bash\npython3 scripts/acquire-current-sources.py --workspace /path/to/source-cache --chromiumos-ref main --chromium-ref main --jobs 4\n```\n\nThe initial local intake utility is `scripts/import-recovery-artifact.py`: it copies a regular file unchanged into a SHA-256-addressed quarantine store and writes a metadata sidecar. It does not extract archives, authenticate publishers, verify signatures, or approve redistribution. Example:\n\n```bash\npython3 scripts/import-recovery-artifact.py ./recovery.bin \\\n  --publisher oem --publisher-name 'Example OEM' \\\n  --board reven --model 'example-model' \\\n  --channel stable --version 'operator-supplied-version' \\\n  --source-url 'https://oem.example.invalid/recovery.bin'\n```\n\nCI validates the policy catalogue and statically parses the importer; it does not fetch source trees or recovery media. Continuous remote source synchronization, signature verification, archive inspection, and trusted artifact promotion remain separate adapter work.
