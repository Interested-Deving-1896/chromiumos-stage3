# V8 assimilation into ChromiumOS-stage3

## Decision

V8 is a first-class, explicit Stage3 subsystem, but its production source and revision remain owned by the canonical Chromium source graph. For a Chromium browser build, the selected Chromium `repo` manifest and its `DEPS` resolution determine the exact V8 revision. Stage3 must not independently select a V8 tip, substitute a GitHub mirror, or combine V8 from one Chromium generation with Blink/V8 bindings from another.

This extends the existing Qt-first browser architecture: Qt 6/QML/KDE Union owns product UI; Blink owns web standards and DOM/layout; V8 owns JavaScript execution; Chromium's build graph, sandbox/process model and rendering stack remain authoritative.

## What the repository search found

The owner-scoped GitHub repository search for `V8` returned these relevant or potentially related projects. A search match is discovery evidence, not proof of upstream status, freshness, buildability, license compatibility or suitability for production.

| Repository | Observed role / disposition |
|---|---|
| [v8](https://github.com/Interested-Deving-1896/v8) | README identifies an unsupported, severely out-of-date Go binding, not canonical V8 source; quarantine |
| [v8-cmake](https://github.com/Interested-Deving-1896/v8-cmake) | Experimental CMake port; GN/Ninja remains authoritative; reference-only |
| [go-v8](https://github.com/Interested-Deving-1896/go-v8) | Legacy Go bindings; quarantine pending maintenance/API/license audit |
| [rusty_v8](https://github.com/Interested-Deving-1896/rusty_v8) | Rust bindings to V8; optional host-side embedding candidate, not Chromium's V8 build |
| [v8-rs](https://github.com/Interested-Deving-1896/v8-rs) | README says not actively maintained; quarantine |
| [v8pp](https://github.com/Interested-Deving-1896/v8pp) | C++ binding/helper library; optional adapter candidate after API and license audit |
| [v8py](https://github.com/Interested-Deving-1896/v8py) | README unavailable in sampled default branch; unknown/quarantined |
| [v8js](https://github.com/Interested-Deving-1896/v8js) | PHP extension embedding V8; separate server-side adapter, not browser runtime |
| [V8-iOS](https://github.com/Interested-Deving-1896/V8-iOS) | Platform-specific embedding candidate; inspect source, ABI, build and license before any target |
| [v8mips](https://github.com/Interested-Deving-1896/v8mips) | Historical MIPS port; architecture research only until modern V8 support and board toolchain qualification |
| [v8z](https://github.com/Interested-Deving-1896/v8z) | Historical S/390 port; architecture research only |
| [v8ppc](https://github.com/Interested-Deving-1896/v8ppc) | Historical PowerPC/AIX port; architecture research only |
| [v8eval](https://github.com/Interested-Deving-1896/v8eval) | Multi-language SWIG bindings targeting V8 7.1; stale and quarantined |
| [V8-R](https://github.com/Interested-Deving-1896/V8-R) | R-language integration candidate; separate optional adapter pending audit |
| [v8-nocr](https://github.com/Interested-Deving-1896/v8-nocr) | Non-Chromium V8 static-library pipeline, Windows-focused; not a replacement for Chromium GN/DEPS |
| [v8-Natives](https://github.com/Interested-Deving-1896/v8-Natives) | Exposes V8 internals; last tested against old Node/Chrome; diagnostic research only, never enable privileged natives in production |
| [v8pp](https://github.com/Interested-Deving-1896/v8pp) | C++ V8 binding helper; optional adapter candidate |
| [v8py](https://github.com/Interested-Deving-1896/v8py) | Python embedding candidate, but repository README was not available in this snapshot; quarantine |
| [mini-v8](https://github.com/Interested-Deving-1896/mini-v8) | Minimal Rust wrapper; optional isolated embedding/test candidate |
| [rusty_v8](https://github.com/Interested-Deving-1896/rusty_v8) | Rust V8 bindings; versioned independently and must match exact V8 source/API |
| [v8-rs](https://github.com/Interested-Deving-1896/v8-rs) | Legacy Rust bindings; quarantine |
| [v8-nuget](https://github.com/Interested-Deving-1896/v8-nuget) | Prebuilt Windows binaries/packages; not suitable for Linux/ChromiumOS production |
| [Javenode](https://github.com/Interested-Deving-1896/Javenode) | Java/Node/V8-related discovery match; README unavailable in sampled default branch; quarantine |
| [Javet](https://github.com/Interested-Deving-1896/Javet) | Java V8 embedding candidate; README unavailable in sampled default branch; quarantine pending full audit |
| [visiblev8](https://github.com/Interested-Deving-1896/visiblev8) | Research instrumentation of V8/Chromium; isolated research profile only, never production browser defaults |
| [plv8](https://github.com/Interested-Deving-1896/plv8) | PostgreSQL procedural-language extension; unrelated to browser runtime, optional server integration only |
| [libv8](https://github.com/Interested-Deving-1896/libv8) | Ruby V8 distribution; README marks project unmaintained; quarantine |
| [fibjs](https://github.com/Interested-Deving-1896/fibjs) | Separate V8-based JavaScript runtime; optional userspace runtime candidate, not Chromium browser runtime |
| [gjstest](https://github.com/Interested-Deving-1896/gjstest) | Test/tooling discovery match; purpose and current status require source audit |
| [Blinker-fluid](https://github.com/Interested-Deving-1896/Blinker-fluid) | Search match with no V8 role established; quarantine pending identification |
| [node-systemd](https://github.com/Interested-Deving-1896/node-systemd) | Node/systemd integration, not V8 engine source; optional system-service adapter only |
| [agent-os](https://github.com/Interested-Deving-1896/agent-os) | Search match only; no V8 integration role established; exclude pending evidence |

The search included duplicate name hits in the original result set; this table normalizes those into unique repositories. The inventory is deliberately conservative: no repository is promoted to the browser's V8 source authority based on its name.

## Integration layers

1. **Canonical browser engine:** Chromium `DEPS` pins V8 alongside Blink and the rest of Chromium. Build V8 only through Chromium's GN/Ninja/depot_tools graph and the selected immutable source snapshot.
2. **Stage3 source and provenance:** record the Chromium manifest revision, resolved V8 git revision, DEPS state, toolchain, target CPU/OS, GN args, patches, license notices and security-fix evidence together.
3. **Chromium consumers:** Blink JavaScript bindings, renderer processes, workers, WebAssembly, extensions and browser services consume the same matched V8 build. Do not inject a second V8 library.
4. **Optional adapters:** Rusty V8, mini-v8, v8pp, Javet, V8-iOS and other language bindings may be evaluated for non-browser tools or isolated services only. Each needs a version/API match, independent ABI and license review, sandboxing, tests and a clear consumer.
5. **Research/quarantine:** VisibleV8 and V8-Natives must not be enabled in production because instrumentation or exposed internals can change security and performance properties.
6. **Architecture research:** historical MIPS, PowerPC and S/390 forks are not evidence that modern upstream V8 supports those targets. Stage3 must verify upstream support, compiler/toolchain, GN args, tests and board ABI before claiming support.

## Required gates

- Resolve V8 SHA from the exact Chromium `DEPS` graph; no floating branch/tag in build inputs.
- Preserve Chromium GN/Ninja/depot_tools and generated build configuration; do not replace with v8-cmake or v8-nocr.
- Verify V8, Blink, Chromium headers, generated bindings and all embedder APIs are from a compatible source snapshot.
- Audit upstream provenance, patches, licenses/SPDX, third-party notices and security advisories.
- Record target architecture, compiler, sysroot, GN args, build flags and artifact hashes.
- Run V8's applicable test suites and Chromium browser/renderer integration tests, including JavaScript, WebAssembly, workers, GC, snapshots/serialization, sandbox/process isolation and performance regressions.
- Keep experimental bindings and instrumentation in separate build targets/processes; never share browser profile secrets or bypass Chromium sandbox boundaries.
- Promote only after reproducible host build, Chromium browser tests and target-board qualification.

## Safety and non-goals

This contract is metadata and validation only. It does not fetch sources, run third-party scripts, build V8, install packages, launch a browser, change devices, flash firmware, sign images or enroll hardware. It does not authorize replacing Chromium's V8 with a fork, building multiple competing browser V8 copies, or using research instrumentation in production.
