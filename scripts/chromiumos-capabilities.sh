#!/usr/bin/env bash
# Read-only capability discovery; never installs packages or mutates the host.
set -euo pipefail
read_release_value() {
  local key="$1" file="$2"
  if [[ -r "$file" ]]; then
    awk -F= -v wanted="$key" '$1 == wanted { sub(/^[^=]*=/, ""); gsub(/"/, ""); print; exit }' "$file"
  fi
}
variant="unknown"; board="unknown"; release_name=""; release_version=""
if [[ -r /etc/lsb-release ]]; then
  release_name="$(read_release_value CHROMEOS_RELEASE_NAME /etc/lsb-release)"
  board="$(read_release_value CHROMEOS_RELEASE_BOARD /etc/lsb-release)"
fi
if [[ -r /etc/os-release ]]; then
  variant="$(read_release_value ID /etc/os-release)"
  release_version="$(read_release_value VERSION_ID /etc/os-release)"
fi
if [[ -n "$release_name" ]]; then variant="$release_name"; fi
if [[ "$board" == "unknown" && -r /etc/chromiumos-stage3-board ]]; then
  board="$(tr -d '\r\n' </etc/chromiumos-stage3-board)"
fi
has_command() { command -v "$1" >/dev/null 2>&1 && printf true || printf false; }
has_path() { [[ -e "$1" ]] && printf true || printf false; }
json_string() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g; s/[^[:print:]]/_/g'; }
cros_sdk=false
[[ -e /etc/cros_chroot_version ]] && cros_sdk=true
portage_tree=false
[[ -d /var/db/repos/gentoo || -d /mnt/host/source/src/third_party/chromiumos-overlay || -d /build ]] && portage_tree=true
printf '{\n'
printf '  "schema_version": 1,\n'
printf '  "probe": "chromiumos-stage3-capabilities",\n'
printf '  "read_only": true,\n'
printf '  "variant": "%s",\n' "$(json_string "$variant")"
printf '  "release_version": "%s",\n' "$(json_string "$release_version")"
printf '  "board": "%s",\n' "$(json_string "$board")"
printf '  "architecture": "%s",\n' "$(json_string "$(uname -m)")"
printf '  "cros_sdk": %s,\n' "$cros_sdk"
printf '  "tools": {"emerge": %s, "crew": %s, "dracut": %s, "veritysetup": %s, "futility": %s, "cgpt": %s},\n' "$(has_command emerge)" "$(has_command crew)" "$(has_command dracut)" "$(has_command veritysetup)" "$(has_command futility)" "$(has_command cgpt)"
printf '  "paths": {"portage_package_db": %s, "gentoo_repository": %s, "chromiumos_overlay": %s},\n' "$(has_path /var/db/pkg)" "$(has_path /var/db/repos/gentoo)" "$(has_path /mnt/host/source/src/third_party/chromiumos-overlay)"
printf '  "portage_tree_candidate": %s\n}\n' "$portage_tree"
