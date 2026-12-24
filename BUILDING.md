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

The current default source baseline is **R158**: ChromeOS Flex Stable M158 (`16868.39.0`). Its public release manifest and Reven board-overlay branch are `release-R158-16868.B`. The dual-source intake and branch checks support this source selection; a full R158 image build has not yet been run or hardware-qualified. The build takes several hours. On success, the builder creates an archive named
`chromiumos_stage3_r<version>_<YYYYMMDD>.tar.gz` in the repository directory.

## Incus-image-server release asset

The GitHub Actions release workflow retains the original gzip archive and also
creates a validated xz-compressed compatibility asset named
`chromiumos-stage3-reven-r<version>-<YYYYMMDD>.tar.xz`. Incus-image-server
consumes that second asset for its `reven` (amd64) backend. The compatibility
step recompresses the same archive; it does not alter the stage3 filesystem.
