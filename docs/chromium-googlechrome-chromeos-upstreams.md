# Chromium, GoogleChrome and ChromeOS upstream ecosystem

## Scope

This integration brings the four requested GitHub destinations into ChromiumOS-stage3 as a typed upstream-source catalog:

- [chromium](https://github.com/chromium) — organization catalog.
- [chromium/chromium](https://github.com/chromium/chromium) — Chromium browser source mirror.
- [GoogleChrome](https://github.com/GoogleChrome) — organization catalog for Chrome-related open-source projects and tooling.
- [chromeos](https://github.com/chromeos) — organization catalog for ChromeOS-related public projects and components.

The machine-readable allowlist is `integrations/upstream-ecosystem.json`. It separates organization pages from actual repositories and records each repository's intended role, canonical-source relationship and ingestion policy.

## Source authority

- Chromium browser source remains canonical at [chromium.googlesource.com/chromium/src](https://chromium.googlesource.com/chromium/src). The GitHub `chromium/chromium` repository is treated as a mirror/discovery surface, not as an authority that can silently supersede the canonical source.
- ChromiumOS platform source remains canonical through [chromium.googlesource.com/chromiumos/manifest](https://chromium.googlesource.com/chromiumos/manifest). The `chromeos` GitHub organization is not a replacement for the manifest or its pinned project revisions.
- `GoogleChrome` is a broad collection of related projects, not one monolithic Chrome source repository. Each repository needs its own purpose, license, provenance and compatibility assessment.
- The `chromium` and `GoogleChrome` organization URLs are catalogs, not Git repositories to clone.

## Seed repository allowlist

| Repository | Initial classification | Integration posture |
|---|---|---|
| `chromium/chromium` | Chromium browser source mirror | Metadata-only; no bulk clone; immutable revision and DEPS resolution required before ingestion |
| `GoogleChrome/lighthouse` | Chrome developer tooling | Candidate only; qualify independently |
| `GoogleChrome/chrome-extensions-samples` | Extension API samples | Documentation/sample candidate; not a platform build input |
| `chromeos/cros-codecs` | ChromeOS codec component candidate | Verify membership and revision against the canonical ChromiumOS manifest before use |
| `chromeos/chromeos.dev` | ChromeOS developer documentation | Documentation candidate; not a platform build input |

These examples are an initial allowlist, not a claim that every repository in either organization belongs in the OS image. Organization membership, repository names and default branches can change; refresh metadata before resolving a source snapshot.

## Integration architecture

1. **Organization catalog:** discover repositories only through bounded, explicit queries. No recursive organization-wide clone or automatic mirroring.
2. **Repository identity:** record owner/name, canonical URL, observed default branch and repository classification.
3. **Revision resolution:** resolve a moving branch to an immutable commit SHA before any source ingestion. Record the timestamp and retrieval evidence.
4. **Provenance and licensing:** inspect repository license, upstream status, commit ancestry, submodules/DEPS, and—where applicable—ChromiumOS manifest membership.
5. **Typed consumers:** browser sources, platform components, developer tools, examples and documentation remain separate types. Qt/KDE control-plane views may display metadata without executing repository content.
6. **Build integration:** only canonical manifest-pinned, board-compatible projects may be considered for a ChromiumOS build. Existing ChromiumOS `repo`, GN/Ninja, Portage/eBuild, board, firmware, verified-boot, recovery and update authority is preserved.

## Chromium scale and ingestion guard

The GitHub metadata lookup reports the `chromium/chromium` mirror as exceptionally large (approximately 69 million KiB in repository-size metadata). Stage3 therefore records its identity and canonical relationship without cloning it. Use the canonical Chromium source workflow and a deliberately scoped, immutable checkout when a specific task requires it.

## Safety and non-goals

- No organization-wide crawling, automatic bulk clone, automatic mirror, source script execution or package installation.
- No automatic ChromiumOS or browser build from this catalog.
- No changes to firmware, partitions, verified boot, signing keys, recovery, enrollment, update policy or device state.
- No replacement of ChromiumOS `repo`, GN/Ninja, Portage/eBuild or board configuration.
- Unverified sources remain quarantined until revision, license, provenance and compatibility checks pass.

The registry validator and fixture tests enforce these boundaries. This is an end-to-end catalog and integration contract, not a claim that full Chromium/ChromeOS source trees have been imported or built.
