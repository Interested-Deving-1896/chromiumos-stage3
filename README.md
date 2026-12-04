# chromiumos-stage3

ChromiumOS stage3 builder based on the [sebanc/chromiumos-stage3](https://github.com/sebanc/chromiumos-stage3) project and maintained in this canonical fork.

## Origin and downstream integration

This repository is the canonical Interested-Deving-1896 fork:

- Canonical source: https://github.com/Interested-Deving-1896/chromiumos-stage3
- Upstream project: https://github.com/sebanc/chromiumos-stage3
- Downstream consumer: https://github.com/Interested-Deving-1896/incus-image-server

The current upstream-derived builder produces the generic `reven` (amd64) stage3. The release workflow preserves its original `chromiumos_stage3_*.tar.gz` archive and additionally publishes an Incus-compatible `chromiumos-stage3-reven-*.tar.xz` asset. The latter is the artifact contract consumed by Incus-image-server's `reven` backend.

This compatibility asset is a recompression of the original stage3 tar archive; its contents are not rebuilt or modified by the packaging step. The release workflow validates the resulting xz archive before publishing it.

## Build

Requirements: root access, Git, curl, tar, gzip, xz, and approximately 10 GB of free disk space.

```bash
git clone https://github.com/Interested-Deving-1896/chromiumos-stage3.git
cd chromiumos-stage3
sudo ./build.sh
```

The build takes several hours and writes an archive named `chromiumos_stage3_r<version>_<YYYYMMDD>.tar.gz`.

## Releases and artifact contract

A push to `main` or a manual workflow dispatch runs the build and release workflow. Each successful release contains:

| Asset | Purpose |
|---|---|
| `chromiumos_stage3_r<version>_<YYYYMMDD>.tar.gz` | Original upstream-style build archive |
| `chromiumos-stage3-reven-r<version>-<YYYYMMDD>.tar.xz` | Incus-image-server-compatible `reven` artifact |

The Incus backend resolves the latest release asset whose name contains `chromiumos-stage3-reven` and ends in `.tar.xz`. It does not require a GitHub token for public releases.

The fork currently provides the `reven` amd64 build only. Incus-image-server's arm64 and hardware-specific boards remain built and published by its own integrated multi-board component; this release workflow does not replace or remove those extensions.

## License

See [LICENSE](LICENSE).
