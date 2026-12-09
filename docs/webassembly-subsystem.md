# WebAssembly subsystem assimilation

## Decision and architecture

WebAssembly is a first-class Stage3 capability, but it is not a second browser engine. Chromium's selected `repo` manifest and `DEPS` graph pin V8; that exact Chromium-matched V8 build supplies the browser's WebAssembly implementation. Blink and Chromium own the WebAssembly JavaScript API, workers, browser lifecycle, origin/isolation policy, renderer sandbox and browser integration. The WebAssembly specification defines the portable module format and execution semantics.

Qt 6/QML/KDE Union owns Stage3 product UI and management surfaces only. It may display module metadata, permissions, diagnostics and lifecycle state; it must not execute modules with ambient host privileges or replace Chromium's WebAssembly implementation.

```text
Chromium repo manifest + DEPS
          |
          v
 Chromium-matched V8 ---- Blink / Chromium WebAssembly APIs
          |                         |
          +---- renderer sandbox, workers, origin/isolation policy
                                    |
                                    v
                          Chromium browser runtime

Optional compiler outputs --> validated immutable .wasm modules
Optional WASI / OCI runtimes --> separate userspace process or worker
Qt 6 / QML / KDE Union ------> management UI, policy and diagnostics
```

## Repository inventory

The owner-scoped GitHub repository search for `WebAssembly` returned 15 repositories. This is a discovery snapshot, not proof of source freshness, upstream relationship, license compatibility, security or production readiness.

| Repository | Role and disposition |
|---|---|
| [assemblyscript](https://github.com/Interested-Deving-1896/assemblyscript) | TypeScript-to-WebAssembly compiler; optional compiler candidate, not a runtime |
| [typescript-types-only-wasm-runtime](https://github.com/Interested-Deving-1896/typescript-types-only-wasm-runtime) | Experimental TypeScript type-level interpreter/demo; research-only |
| [wasmer-js](https://github.com/Interested-Deving-1896/wasmer-js) | Wasmer JS SDK for WASI/WASIX packages; optional isolated userspace runtime adapter |
| [hash-wasm](https://github.com/Interested-Deving-1896/hash-wasm) | Bundled WASM hash algorithms; optional library after cryptographic audit |
| [rust-oci-wasm](https://github.com/Interested-Deving-1896/rust-oci-wasm) | Rust OCI Wasm artifact wrapper; optional distribution adapter, not execution authority |
| [cheerp-meta](https://github.com/Interested-Deving-1896/cheerp-meta) | Cheerp C/C++→WASM/JS compiler metadata; reference-only pending full toolchain audit |
| [quickjs](https://github.com/Interested-Deving-1896/quickjs) | QuickJS compiled to WASM for isolated scripting; not V8 or browser JavaScript |
| [wasi-fs-access](https://github.com/Interested-Deving-1896/wasi-fs-access) | Incomplete README/architecture; quarantine pending permission and source audit |
| [pack](https://github.com/Interested-Deving-1896/pack) | Rust APK/AAB compiler with WASM target; optional tooling candidate; signing remains disabled |
| [wasm-git](https://github.com/Interested-Deving-1896/wasm-git) | README does not establish purpose; quarantine pending source audit |
| [libcurl.js](https://github.com/Interested-Deving-1896/libcurl.js) | README incomplete; quarantine pending implementation and network-permission audit |
| [wax](https://github.com/Interested-Deving-1896/wax) | Experimental multi-target language compiler with WASM backend; optional compiler candidate |
| [wasmagic](https://github.com/Interested-Deving-1896/wasmagic) | libmagic compiled to WASM for file-type detection; optional userspace library |
| [agent-os](https://github.com/Interested-Deving-1896/agent-os) | Separate VM/workload runtime with V8 default and optional Wasmtime; optional isolated runtime, not browser renderer |
| [qt](https://github.com/Interested-Deving-1896/qt) | Qt language bindings; no WebAssembly subsystem role established; excluded from this inventory's runtime/toolchain scope |
| [modern-wasm-starter](https://github.com/Interested-Deving-1896/modern-wasm-starter) | Emscripten/CMake C++→WASM starter; reference-only template |

## Runtime and security boundaries

- Browser WebAssembly stays inside Chromium's renderer and existing process/security architecture. Do not load a second independent engine into Chromium or replace V8.
- Standalone runtimes such as Wasmer or agentOS are separate userspace capabilities. They require explicit process/worker isolation, pinned runtime and WASI ABI, bounded memory/stack/CPU/time, immutable module hashes, reviewed imports/exports and deny-by-default host capabilities.
- WASI filesystem and network access are capabilities, not ambient defaults. A module must not inherit arbitrary host paths, sockets, environment variables, process execution or credentials.
- Cross-origin isolation requirements for threads/shared memory must be explicit; do not weaken browser origin isolation or security headers to make a package work.
- OCI Wasm metadata/distribution is not a trust decision. Verify publisher identity, digest, signature policy, provenance and runtime compatibility before execution.
- Compiler output is untrusted input. Validate target features and imports, preserve reproducible build metadata, and run conformance/fuzzing.
- Hash libraries are not automatically approved for cryptographic or password-storage use merely because they use WebAssembly.
- Experimental language interpreters, demo projects and research tooling never become production defaults by search match alone.

## Source lock and qualification

Every promoted module or toolchain must record immutable repository commits, compiler/linker versions, target feature set, ABI/WASI version, source and artifact hashes, imports/exports, capabilities, licenses, third-party notices and security evidence. Chromium browser builds must record the Chromium manifest commit, DEPS commit and resolved V8 SHA; independent runtime versions are separately pinned.

Qualification includes WebAssembly spec and proposal conformance, Web Platform Tests, module validation/fuzzing, WASI ABI tests, resource-limit and sandbox escape tests, origin/worker/thread isolation, reproducible artifact verification and target-board qualification. Feature proposals such as threads, memory64, exception handling, GC, tail calls and component-model extensions are enabled only when the selected Chromium/V8 revision supports them and policy explicitly qualifies them.

## Safety status

This change is a metadata, documentation and validation contract. It does not clone or build repositories, download or execute modules, grant filesystem/network capabilities, install runtimes, sign APKs, change Chromium feature flags, mutate devices, flash firmware or sign verified-boot images. All such actions remain disabled pending separate qualification and authorization.
