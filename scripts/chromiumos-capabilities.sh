#!/usr/bin/env bash
# Read-only capability discovery; never installs packages or mutates the host.
set -euo pipefail

# A rooted filesystem view makes the probe testable with fixtures. In normal use
# the root is empty and the paths resolve to the live host filesystem.
ROOT="\${CHROMEOS_STAGE3_ROOT:-}"
rooted() { printf '%s%s' "\${ROOT%/}" "$1"; }

read_release_value() {
  local key="$1" file="$2"
  if [[ -r "$file" ]]; then
    awk -F= -v wanted="$key" '$1 == wanted { sub(/^[^=]*=/, ""); gsub(/"/, ""); print; exit }' "$file"
  fi
}
variant="unknown"; board="unknown"; release_name=""; release_version=""
lsb_release="$(rooted /etc/lsb-release)"
os_release="$(rooted /etc/os-release)"
board_file="$(rooted /etc/chromiumos-stage3-board)"
if [[ -r "$lsb_release" ]]; then
  release_name="$(read_release_value CHROMEOS_RELEASE_NAME "$lsb_release")"
  board="$(read_release_value CHROMEOS_RELEASE_BOARD "$lsb_release")"
fi
if [[ -r "$os_release" ]]; then
  variant="$(read_release_value ID "$os_release")"
  release_version="$(read_release_value VERSION_ID "$os_release")"
fi
if [[ -n "$release_name" ]]; then variant="$release_name"; fi
if [[ "$board" == "unknown" && -r "$board_file" ]]; then
  board="$(tr -d '\r\n' <"$board_file")"
fi
has_command() { command -v "$1" >/dev/null 2>&1 && printf true || printf false; }
has_path() { [[ -e "$(rooted "$1")" ]] && printf true || printf false; }
json_string() {
  # Values originate in release metadata; escape JSON metacharacters and
  # replace control characters rather than emitting invalid JSON.
  printf '%s' "$1" | sed ':a;N;$!ba;s/\\/\\\\/g;s/"/\\"/g;s/\n/ /g;s/\r/ /g;s/\t/ /g'
}
cros_sdk=false
[[ -e "$(rooted /etc/cros_chroot_version)" ]] && cros_sdk=true
portage_tree=false
[[ -d "$(rooted /var/db/repos/gentoo)" || -d "$(rooted /mnt/host/source/src/third_party/chromiumos-overlay)" || -d "$(rooted /build)" ]] && portage_tree=true
architecture="\${CHROMEOS_STAGE3_ARCH:-$(uname -m)}"
printf '{\n'
printf '  "schema_version": 1,\n'
printf '  "probe": "chromiumos-stage3-capabilities",\n'
printf '  "read_only": true,\n'
printf '  "variant": "%s",\n' "$(json_string "$variant")"
printf '  "release_version": "%s",\n' "$(json_string "$release_version")"
printf '  "board": "%s",\n' "$(json_string "$board")"
printf '  "architecture": "%s",\n' "$(json_string "$architecture")"
printf '  "cros_sdk": %s,\n' "$cros_sdk"
printf '  "tools": {"emerge": %s, "crew": %s, "dracut": %s, "veritysetup": %s, "futility": %s, "cgpt": %s},\n' "$(has_command emerge)" "$(has_command crew)" "$(has_command dracut)" "$(has_command veritysetup)" "$(has_command futility)" "$(has_command cgpt)"
printf '  "paths": {"portage_package_db": %s, "gentoo_repository": %s, "chromiumos_overlay": %s},\n' "$(has_path /var/db/pkg)" "$(has_path /var/db/repos/gentoo)" "$(has_path /mnt/host/source/src/third_party/chromiumos-overlay)"
printf '  "portage_tree_candidate": %s\n}\n' "$portage_tree"
