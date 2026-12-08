# Owned Chromium/ChromiumOS repository and Qt/KDE desktop integration

## Scope and inventory

The two requested GitHub repository searches are represented by `integrations/owned-chromium-repositories.json`. The inventory records the first two pages of the owner's `Chromium` search and the first page of the `Chromiumos` search (deduplicated). Each result includes its observed default branch, repository size and matching query.

A search match is discovery metadata only. It does **not** mean the repository is canonical, current, safe, licensed for redistribution, a build dependency, or suitable for inclusion in an OS image. The registry deliberately does not clone the repositories or infer that every result is an upstream project.

## Four desktop/session repositories

The shared contract in `integrations/desktop-session-engines.json` pins the inspected repository heads and maps them to all four existing source engines:

| Pipeline | Permitted references |
|---|---|
| Chromium Browser Git-Source-to-Qt | Union as optional Qt style library |
| ChromiumOS Git-Source-to-Qt | Union as optional host control-plane style |
| Chromium Browser Git-Source-to-KDE | Union plus qualified host-side KDE theme/layout references |
| ChromiumOS Git-Source-to-KDE | Union plus qualified host-side KDE theme/layout references |

### Union

`Interested-Deving-1896/union` is a Qt 6/KDE Frameworks style library for QtQuick and QtWidgets, not a browser engine or desktop session. Its CMake metadata requires Qt 6.9 and KDE Frameworks 6 components. It is a candidate for a separately versioned optional UI styling dependency in the Qt/KDE control-plane or a KDE-hosted browser shell. It must not be copied into Chromium's GN/Ninja source tree or treated as ChromiumOS system UI. The inspected REUSE metadata declares BSD-2-Clause annotations; per-file SPDX and complete license coverage must be checked before redistribution.

### chromeos-session

`Interested-Deving-1896/chromeos-session` is a legacy Debian package that downloads a ChromiumOS-flavoured browser build and exposes it as a GNU/Linux desktop session. Its README warns that its lock screen accepts arbitrary passwords/PINs and must not be used to protect sensitive data. Its package maintainer script retrieves a moving `LAST_CHANGE` artifact over HTTP, extracts it with root privileges, and changes ownership under system paths. The Makefile's `everything` target also invokes privileged package install/purge commands.

Disposition: **security quarantine**. Do not execute its scripts, build its package, install it, or include it in either pipeline's runtime output. It may be used only as a read-only historical design/security reference. A future replacement would need a new design with authenticated session handling, HTTPS, immutable verified artifacts, explicit dependency/ABI contracts and no privileged post-install source download.

### ChromeOS-kde

`Interested-Deving-1896/ChromeOS-kde` contains Plasma themes, Aurorae decorations, color schemes, Kvantum assets, layouts and wallpapers. Its GPL-3.0 license file is present, but third-party assets still need individual provenance and license checks. Its installer removes matching theme directories before copying files and can target system-wide `/usr/share` paths when run as root; its uninstaller recursively removes matching paths.

Disposition: metadata-pinned asset candidate only. Do not execute its installer/uninstaller. If selected assets pass review, package them as data with collision-safe paths, ownership manifests and reversible package-managed removal.

### Chrome-OS-kde

`Interested-Deving-1896/Chrome-OS-kde` is an older Plasma/Latte desktop-layout and theme configuration. The inspected repository has no root license file; its layout references third-party widgets/themes and contains a user-specific absolute path. It is not a ChromeOS session manager or system UI.

Disposition: historical visual reference only until license, asset provenance and current Plasma compatibility are established. Do not install the supplied layout or assets automatically.

## Engine boundaries

- The Chromium Browser engines continue to obtain browser source from `https://chromium.googlesource.com/chromium/src`. Qt WebEngine must control the exact Chromium snapshot and patch set; Union is only an optional Qt style dependency.
- The KDE theme/layout references apply only to the KDE pipelines; they are not Qt dependencies. The ChromiumOS engines continue to obtain platform source from `https://chromium.googlesource.com/chromiumos/manifest`. Qt/KDE applications are host-side developer interfaces and do not replace Ash, Chrome, the ChromeOS system UI, `repo`, GN/Ninja, Portage/eBuild, board configuration, firmware, verified boot, recovery or A/B updates.
- Theme assets can be considered only for a separate KDE-hosted developer environment. They must not be deployed into a ChromiumOS image by implication.
- No repository installer, maintainer script, build hook or source download is run by these contracts.

## Validation and next gates

`scripts/validate-desktop-session-engines.py` and `tests/test_desktop_session_engines.py` verify the search inventory, immutable observed references, four pipeline mappings and quarantine/no-install policy. CI validates these metadata contracts only.

Before any future build or package integration: refresh immutable upstream heads; audit full licenses and third-party assets; establish Qt/KF compatibility; review source changes and dependencies; build in isolated CI without host install; produce reproducible artifact and provenance records; and require separate approval for packaging. Device flashing, firmware mutation, vboot signing, enrollment, and production release remain out of scope.
