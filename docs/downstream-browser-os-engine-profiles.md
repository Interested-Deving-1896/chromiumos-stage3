# Downstream Browser and OS Engine Profiles

## Decision

Add a reusable downstream distribution-profile layer to the separately governed **Chromium-Core** and **ChromiumOS-Core** engines. Brave is the first reference family and defines the reusable four-profile template. Vanadium, Vivaldi, Edge, the two KDE families (Falkon and AngelFish), Opera and OperaGX use the same template.

This registry is an architecture and intake contract. A profile is not evidence that its upstream source is open, forkable, licensed for redistribution, compatible with Stage3, secure, or build-qualified.

## Profile inventory

| Family | Browser OEM | Browser Community | OS OEM | OS Community |
|---|---|---|---|---|
| Brave | Brave Browser | Bravium Browser | BraveOS | BraviumOS |
| Vanadium | Vanadium Browser | Vanadium Browser | VanadiumOS | VanadiumOS |
| Vivaldi | Vivaldi Browser | Vivaldium Browser | VivaldiOS | VivaldiumOS |
| Edge | Edge Browser | Edgium Browser | EdgeOS | EdgiumOS |
| KDE Falkon | Falkon Browser | Falkonium Browser | FalkonOS | FalkoniumOS |
| KDE AngelFish | AngelFish Browser | AngelFishium Browser | AngelFishOS | AngelFishiumOS |
| Opera | Opera Browser | Operaium Browser | OperaOS | OperaiumOS |
| OperaGX | OperaGX Browser | OperaGXium Browser | OperaGXOS | OperaGXiumOS |

The two Vanadium entries intentionally retain the requested display names; profile IDs and product-class metadata distinguish OEM and Community distributions.

## Engine ownership

- **Chromium-Core** owns browser source composition, Chromium DEPS and browser build inputs, browser customization layers, browser artifacts and browser release lineage.
- **ChromiumOS-Core** owns the ChromiumOS manifest, overlays, platform components, kernel/board, image/update/recovery and OS release lineage.
- An OS profile consumes only an explicitly pinned and independently qualified browser artifact. It does not inherit browser branch numbers, milestone identifiers, signing identities, update services or release authority.
- FSA source updates remain reviewable PRs. BDFS stores immutable source/artifact provenance and qualification evidence. Neither system grants automatic promotion.

## Brave reference template

1. **Brave Browser — OEM Product** (`brave_browser_oem`): Chromium-Core browser profile with a Brave customization scope.
2. **Bravium Browser — Community Product** (`bravium_browser_community`): community distribution in Chromium-Core. It is a distinct product identity, not permission to reuse Brave trademarks/assets or proprietary components.
3. **BraveOS — OEM Product** (`braveos_oem`): ChromiumOS-Core OS distribution profile; it may consume only a qualified pinned browser artifact.
4. **BraviumOS — Community Product** (`braviumos_community`): community OS distribution profile with the same independent OS authority and qualification gates.

The existing Brave integration samples upstream brave/brave-core and the owned fork Interested-Deving-1896/brave-core, but explicitly leaves fork ancestry, patch inventory, license/security review and build qualification incomplete. This profile layer does not silently resolve those findings.

## Subsequent families

- **Vanadium:** both Browser product classes use the Vanadium name as requested; OS OEM and Community profiles remain separately identified. Source composition, patch ancestry, signing, update and distribution rights require independent review.
- **Vivaldi/Vivaldium:** Vivaldi is the OEM identity; Vivaldium is the proposed community identity. Do not assume Vivaldi proprietary source, services, assets or trademarks are available for reuse. The community profile must use independently reviewable and redistributable inputs.
- **Edge/Edgium:** Edge is the OEM identity; Edgium is the proposed community identity. Do not assume Microsoft Edge source, proprietary components, services, assets or trademarks are available for reuse. The community profile must use independently reviewable and redistributable inputs.

## KDE browser families

- **Falkon:** Falkon Browser — OEM Product; Falkonium Browser — Community Product; FalkonOS — OEM Product; FalkoniumOS — Community Product. Falkon is a KDE/Qt WebEngine browser reference. The browser profile remains owned by Chromium-Core only as a downstream browser product contract; its Qt WebEngine/Chromium dependency must be pinned and qualified independently. ChromiumOS-Core owns the OS profiles and consumes only qualified pinned browser artifacts.
- **AngelFish:** AngelFish Browser — OEM Product; AngelFishium Browser — Community Product; AngelFishOS — OEM Product; AngelFishiumOS — Community Product. AngelFish (Angelfish upstream project spelling) is treated as a KDE Kirigami/Qt Quick adaptive-browser UX and integration reference, not assumed to be a Chromium/Blink browser implementation. Its browser profile is an integration/product profile in Chromium-Core; engine compatibility, embedding boundaries and source scope require explicit audit before implementation.

Falkonium and AngelFishium are proposed community product identities. They must be built only from independently reviewable, redistributable inputs; neither name grants upstream trademark, source, artwork or service rights.

## Existing KDE source-audit evidence

The separate KDE Union Browser contract records a bounded read-only source sample dated 2026-12-08:

- **Falkon:** canonical [KDE/falkon](https://github.com/KDE/falkon); owned comparison fork [Interested-Deving-1896/falkon](https://github.com/Interested-Deving-1896/falkon). At the 2026-12-07 sampled commits, GitHub compare reported the fork tip as merge base and upstream 169 commits ahead, with the fork 0 commits ahead. The sample is not a current immutable source lock or a complete tree/license audit.
- **Angelfish:** canonical [KDE/angelfish](https://github.com/KDE/angelfish); owned comparison fork [Interested-Deving-1896/angelfish](https://github.com/Interested-Deving-1896/angelfish). At the 2026-12-07 sampled commits, GitHub compare reported the fork tip as merge base and upstream 168 commits ahead, with the fork 0 commits ahead. The sample is not a current immutable source lock or a complete tree/license audit.

The prior audit describes Falkon as a Qt Widgets / QtWebEngine Widgets desktop browser and Angelfish as a Kirigami / Qt Quick adaptive browser using QtWebEngine Quick. These are distinct QtWebEngine application lineages, not proof that either is implemented on Chromium's native Blink browser stack. Refresh current upstream/fork refs, dependency locks, complete source/license notices, security posture and build compatibility before assigning immutable revisions or enabling either profile. The existing KUB contract remains the detailed source of this read-only audit and browser integration boundary.

## Opera browser families

- **Opera:** Opera Browser — OEM Product; Operaium Browser — Community Product; OperaOS — OEM Product; OperaiumOS — Community Product.
- **OperaGX:** OperaGX Browser — OEM Product; OperaGXium Browser — Community Product; OperaGXOS — OEM Product; OperaGXiumOS — Community Product.
- Opera and Opera GX use Chromium/Blink technology, but their product source/customization layers are not treated as fully open source. The OEM profiles are intake contracts only: no proprietary Opera source, services, assets, binaries or trademarks are assumed available for source builds or redistribution.
- Operaium and OperaGXium community profiles are separate Chromium-Core implementations. They may use Chromium and independently implemented, reviewable, redistributable features, but must not copy proprietary Opera/Opera GX code, services, assets or branding without documented permission.
- The community OS profiles follow ChromiumOS-Core's independent manifest and release authority and consume only explicitly pinned, independently qualified browser artifacts. No Opera browser source or trademark rights are inherited by an OS profile.
- Opera Software's own disclosures describe Opera browsers as incorporating Chromium technology and distinguish the company's proprietary product layers from open-source components. Source inventory, per-component licensing, patch provenance, trademark review and security/build qualification remain pending. See Opera Limited's [2025 Form 20-F](https://www.sec.gov/Archives/edgar/data/1737450/000173745026000005/opra-20251231.htm) for its description of Opera and Opera GX and Chromium-derived browser technology, and Opera's [security engineering overview](https://blogs.opera.com/security/2017/01/legacy-opera-presto-source-code-appearance-online-sharing-sites/) for its explanation of the distinction between Chromium/Blink and Opera's product layer. These sources establish technical context only; they do not grant source, trademark or redistribution rights.

## Required gates before build or distribution

- Immutable source revision and complete dependency/DEPS lock.
- Upstream ancestry and fork-only patch inventory where a fork is involved.
- Per-component license and redistribution review.
- Trademark, product-name, icon, artwork and brand-asset review.
- Security, vulnerability, sandbox, privacy and update-channel review.
- Reproducible build and artifact provenance/SBOM.
- Independent browser and OS release qualification and approval.
- For OS profiles: board, kernel, firmware, boot, recovery, update and device qualification remain separate. No profile name confers firmware-signing or device-write permission.

## Current state and safety

All 32 profiles are registered as `discovery_pending`; no source revisions are asserted. The registered families are architecture profiles, not completed integrations. No repositories are cloned, builds or package hooks executed, browsers installed, images built, releases published, keys used, devices changed, firmware flashed or updates rolled out by this contract.

OEM Product and Community Product are distribution/governance classifications only. They do not grant trademark rights, OEM certification, security status, upstream endorsement or redistribution permission.
