# Brave Core integration: Chromium Browser Core and ChromiumOS Core

## Decision

Assimilate the upstream Brave Core project and the Interested-Deving-1896 fork into ChromiumOS-stage3 as a separately governed browser-customization layer. Do not merge Brave Core source into the Chromium or ChromiumOS source trees, and do not make Brave Core the operating-system authority.

The requested names are adopted as Stage3 architecture profiles:

- **Chromium-Core** (machine ID: `chromium_browser_core`): Chromium source + the selected browser customization layer + pinned DEPS/CIPD/toolchain inputs. The default browser implementation remains Chromium; Brave Core is an optional, separately qualified distribution/customization profile.
- **ChromiumOS-Core** (machine ID: `chromiumos_core`): the selected ChromiumOS repo manifest, overlays, platform components, kernel/board sources and Stage3 integration. It owns the OS image, boot, update, recovery and platform-security contracts.
- **Brave Core**: browser-specific Chromium patches, APIs, assets and build/sync orchestration. It does not replace Chromium, Blink, V8, ChromiumOS init, Portage, kernel, drivers, verified boot or OS update/recovery.

The two profiles share FSA/BDFS provenance and qualification infrastructure but retain distinct source graphs and release authorities.

## Upstream and owned-fork discovery

Upstream: `brave/brave-core` (default branch `master`).
Owned fork: `Interested-Deving-1896/brave-core` (default branch `master`).

Read-only repository metadata and file inspection on 2026-12-09 found:

| Signal | Upstream | Owned fork |
|---|---|---|
| Repository size (GitHub metadata) | 5,098,421 | 3,845,747 |
| package.json version | 1.103.23 | 1.92.32 |
| Chromium source tag | 160.0.8195.11 | 148.0.7778.96 |
| Chromium source URL | chromium.googlesource.com/chromium/src.git | same |
| License field | MPL-2.0 | MPL-2.0 |
| Node/npm engine declarations | Node >=24.11.1 <25, npm >=11.6.2 | Node >=24.11.1 <25, npm >=11.6.2 |

This is a material version gap: the owned fork's sampled Brave package and Chromium pin are older than upstream's sampled values. Repository sizes and package versions are not commit ancestry evidence. A full fork-only commit/patch inventory, exact shared ancestor, submodule/dependency graph comparison and license/security audit remain required. Do not fast-forward, reset or overwrite the owned fork on the basis of these metadata samples.

The owned fork README currently describes its origin as having no upstream fork and presents a project mirror chain. That conflicts with the observed upstream relationship to `brave/brave-core`; correct its provenance metadata in a separate reviewed change before relying on it for automated FSA sync.

## Build and dependency model

Brave's README describes `brave-core` as mounted at `src/brave` in a Chromium checkout. Its `package.json` config pins a Chromium tag and points at the canonical Chromium googlesource repository. `DEPS` adds further pinned repositories and hooks. The build graph is therefore a coordinated multi-repository graph, not a standalone browser package.

- Chromium Browser source and DEPS remain Chromium's authority.
- Brave Core source/patches remain Brave's authority.
- Node/pnpm tooling is a build orchestrator dependency, not the browser runtime.
- FSA records each source URL, ref, resolved commit, patch series, DEPS/CIPD inputs, toolchain and license/provenance evidence.
- BDFS stores immutable source snapshots and build artifacts with provenance/SBOM and qualification status. A digest establishes identity, not trust.
- Never run `pnpm install`, lifecycle scripts, gclient hooks, bootstrap scripts or build commands during discovery. Review them first in a disposable, network-restricted build environment.

## FSA policy

1. Discover upstream and fork refs read-only.
2. Resolve the fork's upstream ancestry and identify fork-only commits and local patches.
3. Generate immutable source locks for the complete Chromium + Brave + DEPS graph.
4. Report drift and propose updates through dedicated branches and draft PRs.
5. Run license, vulnerability, patch applicability, reproducibility and security gates before artifact promotion.
6. Never force-push, rewrite history, reset the owned fork, automatically merge, or promote unqualified sources.

The upstream Brave repository is not writable by this project. Updates flow into the owned fork only through reviewable changes under its existing ownership and branch protections.

## ChromiumOS-Core relationship

Brave Core is consumed only by the browser profile. ChromiumOS-Core consumes ChromiumOS's manifest-selected platform source graph. The OS may package a qualified Brave browser build, but it must not inherit Brave's browser build hooks as privileged OS hooks. Browser data, credentials, profiles and extension state remain isolated from system services. Browser sandboxing and Chromium's process/security boundaries remain intact.

Qt/QML/KDE remains the default Stage3 product UI architecture already defined by ChromiumOS-stage3. Brave's Chromium browser surface is a browser implementation/profile, not a replacement for the Qt/KDE shell or system UI.

## Current completion boundary

This change adds architecture, source inventory metadata, schema validation and CI policy. It does not import the multi-gigabyte repositories, run package managers, execute upstream hooks, build Chromium/Brave/ChromiumOS, package or install a browser, change device state, flash firmware or sign verified-boot images.
