# Building the ChromiumOS Stage3

## Requirements

- Root access
- Git and coreutils
- Approximately 10 GB of free disk space
- A working network connection

## Get the canonical fork

```bash
git clone -b main https://github.com/Interested-Deving-1896/chromiumos-stage3.git
cd chromiumos-stage3
```

## Build

```bash
sudo ./build.sh
```

The build takes several hours. On success, the builder creates an archive named
`chromiumos_stage3_r<version>_<YYYYMMDD>.tar.gz` in the repository directory.

## Incus-image-server release asset

The GitHub Actions release workflow retains the original gzip archive and also
creates a validated xz-compressed compatibility asset named
`chromiumos-stage3-reven-r<version>-<YYYYMMDD>.tar.xz`. Incus-image-server
consumes that second asset for its `reven` (amd64) backend. The compatibility
step recompresses the same archive; it does not alter the stage3 filesystem.
