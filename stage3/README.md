# Stage3 profiles

The canonical pipeline contracts are:

- `profiles/chromium-browser.json` — Chromium Browser Stage3.
- `profiles/chromiumos.json` — ChromiumOS Stage3.
- `schema/stage3-profile.schema.json` — shared profile schema.

Both profiles share the BDFS blend mountpoint but have distinct BTRFS upper subvolumes, writable scopes, source authorities and artifact namespaces. The current admission state is contract-only; no BDFS mount or build is enabled. See [the architecture contract](../docs/architecture/bdfs-stage3-dual-pipeline.md).
