# Chromium headless automation integration

## Decision

Assimilate headless Chromium as a **host-side automation and test capability** adjacent to the Chromium Browser and ChromiumOS Git-source-to-Qt/KDE pipelines. It is not a new ChromiumOS browser, a replacement for Ash/Chrome, or a replacement for Chromium's native source/build/release authority.

The machine-readable contract is [`integrations/headless-chromium.json`](../integrations/headless-chromium.json). It is declarative and intentionally leaves runtime execution disabled until the runner, browser binary and isolation controls are qualified.

## What the four references contribute

1. **Chromium upstream headless README** — canonical implementation guidance. Headless Chromium supports server-side rendering, DOM/metadata extraction and screenshots through the same modern web platform. It documents DevTools Protocol control and Node clients. The README's `lkgr` URL is a moving reference, not a reproducible build pin.
2. **Chrome for Developers** — describes unified headless/headful Chrome. Modern headless uses the same browser implementation; the legacy headless implementation became a separate `chrome-headless-shell` binary from M132. Stage3 therefore defaults to unified `--headless` and only permits the shell as an explicit compatibility target.
3. **Browserless** — operational guidance for CDP-based automation and managed remote browser infrastructure. Browserless is an optional external provider adapter, not a required dependency or trusted upstream for Chromium. Remote service use requires explicit endpoint/credential configuration, network policy and privacy/retention review.
4. **Rust `headless_chrome` crate** — an optional Rust client for CDP. The supplied docs currently identify crate version 1.0.22. It is not fully Puppeteer-compatible; Cargo.lock, transitive dependency audit and explicit browser binary selection are required before use.

## Proposed component model

- **Runtime:** Chromium from the canonical googlesource source, built or obtained only at an immutable, verified revision.
- **Protocol:** Chrome DevTools Protocol (CDP), with the debugging endpoint bound to loopback by default.
- **Primary JavaScript client:** Puppeteer for Chromium-only automation.
- **Alternative JavaScript client:** Playwright when isolated browser contexts or multi-engine testing are useful.
- **Rust client:** `headless_chrome` as an optional adapter for Rust-native test harnesses.
- **Remote provider:** Browserless as an opt-in adapter behind the same automation interface.
- **Consumers:** Chromium Browser and ChromiumOS host-side Qt/KDE test, screenshot, PDF and metadata workflows.

No single framework is made mandatory. A future neutral job contract should carry the immutable browser identity, client identity, test target, temporary profile, resource budget, timeout, allowed network destinations and output manifest.

## Version and source rules

- Resolve Chromium's moving `lkgr` ref to a full commit SHA before a build or test artifact is accepted.
- Pin the browser binary version and SHA-256; retain its source revision, build provenance and license/SBOM evidence.
- Match Puppeteer/Playwright/Rust client versions to the actual browser protocol surface; do not assume arbitrary versions are interchangeable.
- Use unified `--headless` for current Chrome/Chromium by default. Use `chrome-headless-shell` only when a test explicitly targets the legacy shell implementation.
- Never silently download a moving browser binary during a privileged or release job.

## Security and containment

Headless mode is not a security boundary. Browser automation loads untrusted web content and executes page JavaScript. Any future runner must:

- run as a dedicated unprivileged account inside an isolated container/VM;
- preserve Chromium's sandbox; `--no-sandbox` is not an accepted default or workaround;
- bind CDP to loopback and never expose an unauthenticated debugging port publicly;
- use a fresh temporary browser profile per job and never read a user's normal Chrome profile;
- prevent page JavaScript from receiving CI secrets or host credentials;
- apply explicit outbound network allowlists, filesystem restrictions, CPU/memory/PID limits and hard timeouts;
- clean up the entire browser process tree and temporary profile even after crashes;
- treat screenshots, PDFs, downloads, DOM dumps and logs as potentially sensitive artifacts with retention controls;
- require authentication, secret-store handling, data-residency review and provider-policy review for Browserless or any other remote browser.

The integration does not authorize credentialed browsing, account changes, purchases, form submissions against production services, scraping outside permitted scope, or any device/firmware/verified-boot mutation.

## Pipeline relationship

The headless capability may later be consumed by:

- Chromium Browser Git-Source-to-Qt/KDE: host-side browser UI, rendering and regression tests;
- ChromiumOS Git-Source-to-Qt/KDE: host-side developer-console and integration tests for metadata/control-plane applications.

It must not be placed inside the ChromiumOS system root or replace Ash/Chrome. It must not bypass `repo`, GN/Ninja, Portage/eBuild, board configuration, official image build, recovery, A/B update or signing workflows.

## Implementation status and next gates

This change adds the architecture contract, documentation, validator, fixture tests and CI checks only. It does **not** install Puppeteer, Playwright, Rust crates or Chrome; download a browser binary; open a CDP port; run website automation; create a Browserless account; or execute a browser in CI.

Runtime enablement is a separate gated phase after an isolated runner and immutable browser artifact have been qualified. Initial smoke tests should use a local static fixture, loopback CDP, no credentials, no external network, bounded resources and a disposable profile. Only then should controlled external-site tests be considered.
