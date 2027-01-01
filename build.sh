#!/usr/bin/env bash

set -e

chromiumos_short_version=R158

chromiumos_long_version=$(git ls-remote https://chromium.googlesource.com/chromiumos/third_party/kernel/ | grep "refs/heads/release-${chromiumos_short_version}" | head -1 | sed -e 's#.*\t##' -e 's#chromeos-.*##' | sort -u | cut -d'-' -f2,3)

chromiumos_board=reven

rm -rf ./chroot
mkdir ./chroot
curl -L https://geo.mirror.pkgbuild.com/iso/latest/archlinux-bootstrap-x86_64.tar.zst -o /tmp/archlinux-bootstrap.tar.zst
tar --zstd --strip 1 -xf /tmp/archlinux-bootstrap.tar.zst -C ./chroot

cat >./chroot/init <<CHROOT_INIT
#!/bin/bash
set -e

export PATH=/usr/sbin:/usr/bin:/sbin:/bin
export TERM=xterm-256color
# The bootstrap enters this script through env -i; embed the selected mode before that boundary.
export CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE='${CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE:-auto}'

echo 'nameserver 8.8.8.8' > /etc/resolv.conf

cur_speed=0; for i in https://geo.mirror.pkgbuild.com https://mirrors.rit.edu/archlinux https://archlinux.mirror.digitalpacific.com.au; do if ! avg_speed=\$(curl -fsS -m 5 -r 0-1048576 -w '%{speed_download}' -o /dev/null --url "\${i}/core/os/x86_64/core.db" 2> /dev/null); then avg_speed=0; fi; echo Download speed rating for mirror \${i} is \${avg_speed}; if [ \${avg_speed} -gt \${cur_speed} ]; then cur_speed=\${avg_speed}; default_mirror=\${i}; fi; done; echo Using mirror \${default_mirror}; sed -i "s@#Server = \${default_mirror}@Server = \${default_mirror}@g" /etc/pacman.d/mirrorlist

pacman-key --init
pacman-key --populate
pacman -Syu --noconfirm --needed git openssh python sudo tar xz zstd

useradd -s /bin/bash -m 'temp'
echo -e 'temp\ntemp' | passwd 'temp'
echo 'temp      ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/90-wheel
cd /home/temp

sudo -u temp env "CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE=${CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE:-auto}" bash << 'CHROOT_USER'
set -e
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
mkdir -p ./build_env/chromiumos
cd ./build_env/chromiumos
git clone https://chromium.googlesource.com/chromium/tools/depot_tools.git ../depot_tools
export PATH=/home/temp/build_env/depot_tools:/usr/sbin:/usr/bin:/sbin:/bin
repo init -u https://chromium.googlesource.com/chromiumos/manifest.git -b release-${chromiumos_long_version} -g minilayout < /dev/null
repo sync -j4

cros_sdk -- env "CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE=${CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE:-auto}" bash -s <<'CHROMIUMOS_BUILD'
set -e
# Pass the selector as argv: cros_sdk sanitizes the SDK environment, so an
# environment assignment on its command line is not a reliable transport.
toolchain_mode="${CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE:-auto}"
# Install the host SDK/toolchain before setting up or emerging the board sysroot.
# ChromiumOS cross-compilation relies on host-side compiler wrappers; target sysroot
# GCC cannot bootstrap those wrappers while it is itself being compiled.
sudo emerge --getbinpkg --usepkgonly virtual/target-chromium-os-sdk
rm -rf /mnt/host/source/src/platform/vboot_reference /mnt/host/source/src/aosp/external/avb
git clone -b release-${chromiumos_long_version} https://chromium.googlesource.com/chromiumos/platform/vboot_reference /mnt/host/source/src/platform/vboot_reference
git clone -b android16-release https://android.googlesource.com/platform/external/avb /mnt/host/source/src/aosp/external/avb
# Initialize the Reven sysroot without setup_board's default SDK-wide toolchain refresh.
# That refresh targets / (the SDK root) and currently fails on the SDK profile's
# chromiumos:features/llvm parent before board setup completes. The explicit,
# board-only toolchain reconciliation below runs after initialization against
# /build/${chromiumos_board} instead.
# Select the setup_board toolchain-refresh switch from this pinned Chromite CLI.
# Auto mode prefers the newer spelling when available, then falls back to the
# legacy spelling. An explicit selection is never silently substituted.
case "${toolchain_mode}" in
  auto|skip|no) ;;
  *)
    echo "Invalid CHROMEOS_SETUP_BOARD_TOOLCHAIN_MODE='${toolchain_mode}'; expected auto, skip, or no." >&2
    exit 2
    ;;
esac
setup_board_help="$(setup_board --help 2>&1 || true)"
has_skip=0
has_no=0
if grep -Eq '(^|[[:space:],])--skip-toolchain-update([=[:space:],]|$)' <<< "${setup_board_help}"; then
  has_skip=1
fi
if grep -Eq '(^|[[:space:],])--no-toolchain-update([=[:space:],]|$)' <<< "${setup_board_help}"; then
  has_no=1
fi
case "${toolchain_mode}" in
  auto)
    if (( has_no )); then
      setup_board_toolchain_flag=--no-toolchain-update
    elif (( has_skip )); then
      setup_board_toolchain_flag=--skip-toolchain-update
    else
      echo "setup_board exposes neither supported toolchain-refresh switch." >&2
      printf '%s\n' "${setup_board_help}" >&2
      exit 1
    fi
    ;;
  skip)
    if (( ! has_skip )); then
      echo "Requested --skip-toolchain-update, but this setup_board does not advertise it." >&2
      printf '%s\\n' "${setup_board_help}" >&2
      exit 1
    fi
    setup_board_toolchain_flag=--skip-toolchain-update
    ;;
  no)
    if (( ! has_no )); then
      echo "Requested --no-toolchain-update, but this setup_board does not advertise it." >&2
      printf '%s\\n' "${setup_board_help}" >&2
      exit 1
    fi
    setup_board_toolchain_flag=--no-toolchain-update
    ;;
esac
echo "setup_board toolchain mode: ${toolchain_mode}; selected flag: ${setup_board_toolchain_flag}"
setup_board --board="${chromiumos_board}" "${setup_board_toolchain_flag}"
# Reconfigure the toolchains in the Reven board sysroot, not the SDK host
# root. The subsequent Stage3 GCC bootstrap runs inside /build/${chromiumos_board},
# where gcc-config and the target compiler wrappers must be selected and present.
# Chromite's --sysroot option applies package reconciliation and active GCC/
# binutils profile selection to this exact root.
board_root="/build/${chromiumos_board}"
# Restrict reconciliation to board toolchains. Chromite's board setup path
# uses --targets=boards with --include-boards; the default target set is the
# SDK and includes host/SDK packages that do not belong in this board sysroot.
# Confirm the requested root is the actual Reven sysroot before mutating it.
resolved_board_root="$(readlink -f "${board_root}")"
if [[ ! -d "${board_root}/etc/portage" || ! -L "${board_root}/etc/portage/make.profile" ]]; then
  echo "Reven board sysroot/profile is not initialized: ${board_root}" >&2
  ls -ld "${board_root}" "${board_root}/etc/portage" "${board_root}/etc/portage/make.profile" 2>&1 || true
  exit 1
fi
if [[ "${resolved_board_root}" != "${board_root}" ]]; then
  echo "Reven board sysroot resolves unexpectedly: ${board_root} -> ${resolved_board_root}" >&2
  exit 1
fi
sudo cros_setup_toolchains --reconfig --targets=boards --include-boards=${chromiumos_board} --sysroot="${board_root}"
# GCC's sysroot wrapper derives its real compiler path from its invocation name:
# when invoked as <target>-cc it executes <target>-cc.real. The GCC 15 toolchain
# currently installs <target>-gcc.real and makes <target>-cc an alias of gcc,
# but omits the compatibility alias. ChromiumOS's earlier GCC ebuild explicitly
# created cc.real -> gcc.real for this reason (crbug.com/1090449). Recreate that
# idempotent alias inside the board root, and only when gcc.real exists.
cross_target=x86_64-cros-linux-gnu
cross_gcc_real="${board_root}/usr/bin/${cross_target}-gcc.real"
cross_cc_real="${board_root}/usr/bin/${cross_target}-cc.real"
if [[ -x "${cross_gcc_real}" && ! -e "${cross_cc_real}" ]]; then
  sudo ln -s "${cross_target}-gcc.real" "${cross_cc_real}"
fi
# Verify the board-root profile and the exact compiler-wrapper contract used by
# the later chrooted GCC bootstrap. Do not infer host-root state from this check.
if [[ ! -x "${cross_gcc_real}" || ! -x "${cross_cc_real}" ]]; then
  echo "Reven board-root GCC real compiler or cc compatibility alias is unavailable." >&2
  echo "Board toolchain configuration:" >&2
  cros_setup_toolchains --show-board-cfg=${chromiumos_board} >&2 || true
  echo "Board-root GCC selection:" >&2
  sudo env ROOT="${board_root}" gcc-config -c "${cross_target}" >&2 || true
  echo "Board-root GCC/binutils profile files:" >&2
  find "${board_root}/etc/env.d/gcc" "${board_root}/etc/env.d/binutils" -maxdepth 1 -type f -print -exec sed -n '1,80p' {} \\; 2>&1 || true
  echo "Board-root target compiler candidates:" >&2
  find "${board_root}/usr/bin" "${board_root}/usr/libexec" "${board_root}/usr/lib/gcc" -maxdepth 3 \\( -name "*${cross_target}*" -o -name "gcc.real" -o -name "cc.real" \\) -print 2>/dev/null | head -100 >&2 || true
  echo "Target toolchain package set:" >&2
  cros_setup_toolchains --show-packages "${cross_target}" >&2 || true
  exit 1
fi
"${cross_cc_real}" -dumpmachine
sudo rm /mnt/host/source/src/third_party/chromiumos-overlay/profiles/targets/chromeos/package.provided
sudo rm /mnt/host/source/src/third_party/chromiumos-overlay/profiles/targets/chromeos/package.mask
sudo sed -i -z 's@local targetenv@local targetenv\n\treturn@g' /mnt/host/source/src/third_party/chromiumos-overlay/profiles/base/profile.bashrc
sudo rm -f /mnt/host/source/src/third_party/chromiumos-overlay/sys-apps/sed/sed.bashrc
sudo rm -f /mnt/host/source/src/third_party/chromiumos-overlay/sys-devel/bc/bc.bashrc
sudo rm -f /mnt/host/source/src/third_party/chromiumos-overlay/sys-apps/mawk/mawk.bashrc
# Preserve the ChromiumOS GCC host-wrapper installation: it creates cc.real and the compiler wrapper links required by the build.
sudo sed -i '/virtual\/perl-Math-BigInt/d' /mnt/host/source/src/third_party/portage-stable/dev-lang/perl/perl-*.ebuild
echo -e '#!/bin/bash\nexec \$1' | sudo tee /mnt/host/source/src/platform2/common-mk/meson_test.py
sudo sed -i '/sys-libs\/glibc/!d' /build/reven/etc/portage/profile/package.provided
echo -e 'FEATURES="-buildpkg -collision-detect -force-mirror -getbinpkg -protect-owned -sandbox -splitdebug -usersandbox"\nMAKEOPTS="--jobs 2"\nEMERGE_DEFAULT_OPTS="--jobs 2"\nUSE="-hardened -pam"' | sudo tee /build/reven/etc/portage/make.conf
sudo mkdir -p /build/reven/etc/portage/env /build/reven/etc/portage/profile
echo -e 'sys-libs/libxcrypt static-libs' | sudo tee /build/reven/etc/portage/profile/package.use
echo -e 'dev-util/cmake cmake.conf\ndev-lang/perl perl.conf' | sudo tee /build/reven/etc/portage/package.env
echo -e 'CXXFLAGS="-fexceptions -funwind-tables -fasynchronous-unwind-tables"\nCXXEXCEPTIONS=1' | sudo tee /build/reven/etc/portage/env/cmake.conf
echo -e 'EXTRA_ECONF="-Dbyteorder=1234"' | sudo tee /build/reven/etc/portage/env/perl.conf
emerge-${chromiumos_board} sys-apps/baselayout
echo -e "root:x:0:0:root:/root:/bin/bash\nportage:x:250:250:portage:/var/tmp/portage:/bin/false" | sudo tee /build/reven/etc/passwd
echo -e "portage::250:portage" | sudo tee /build/reven/etc/group
emerge-${chromiumos_board} acct-user/chronos acct-group/chronos acct-group/root app-admin/sudo app-alternatives/awk app-alternatives/gzip app-arch/cpio app-editors/nano app-misc/ca-certificates app-misc/jq app-misc/mime-types app-shells/bash chromeos-base/vboot_reference dev-build/libtool dev-build/meson dev-debug/strace dev-lang/go dev-lang/perl dev-lang/python dev-lang/python-exec dev-lang/python-exec-conf dev-libs/json-glib dev-libs/libtasn1 dev-python/ensurepip-pip dev-python/ensurepip-setuptools dev-python/ensurepip-wheels dev-python/installer dev-python/packaging dev-python/setuptools dev-python/wheel dev-util/cmake dev-util/ninja dev-util/pkgconf dev-vcs/git media-libs/libjpeg-turbo media-libs/libpng net-misc/curl net-misc/rsync net-misc/wget sys-apps/attr sys-apps/coreutils sys-apps/diffutils sys-apps/file sys-apps/findutils sys-apps/flashrom sys-apps/gawk sys-apps/grep sys-apps/install-xattr sys-apps/locale-gen sys-apps/mawk sys-apps/sandbox sys-apps/sed sys-apps/shadow sys-apps/texinfo sys-apps/util-linux sys-boot/efibootmgr sys-devel/autoconf sys-devel/autoconf-wrapper sys-devel/automake sys-devel/automake-wrapper sys-devel/binutils sys-devel/binutils-config sys-devel/bison sys-devel/flex sys-devel/gcc sys-devel/gcc-config sys-devel/gdb sys-devel/gnuconfig sys-devel/m4 sys-devel/make sys-devel/patch sys-fs/dosfstools sys-fs/ntfs3g sys-kernel/linux-headers sys-libs/libxcrypt sys-process/procps
sudo mkdir /build/reven/dev /build/reven/proc /build/reven/sys
sudo rm -r /build/reven/etc/make.conf* /build/reven/build /build/reven/packages /build/reven/sys-include /build/reven/usr/local /build/reven/tmp/portage
sudo sed -i '/features\/llvm/d' /mnt/host/source/src/third_party/chromiumos-overlay/profiles/default/linux/amd64/10.0/chromeos/parent
sudo sed -i -z 's@eapply "\${WORKDIR}/patch"@eapply "\${WORKDIR}/patch"\n\teapply "\${FILESDIR}/libcpp-enable-nls.patch"@g' /mnt/host/source/src/third_party/chromiumos-overlay/sys-devel/gcc/gcc-*.ebuild
sudo mkdir -p /build/reven/mnt/host/source/src/third_party
sudo cp -r /mnt/host/source/src/overlays /build/reven/mnt/host/source/src/
sudo cp -r /mnt/host/source/src/third_party/eclass-overlay /build/reven/mnt/host/source/src/third_party/
sudo cp -r /mnt/host/source/src/third_party/portage-stable /build/reven/mnt/host/source/src/third_party/
sudo cp -r /mnt/host/source/src/third_party/chromiumos-overlay /build/reven/mnt/host/source/src/third_party/
echo -e '[chromiumos]\nlocation = /mnt/host/source/src/third_party/chromiumos-overlay\n\n[portage-stable]\nlocation = /mnt/host/source/src/third_party/portage-stable\n\n[eclass-overlay]\nlocation = /mnt/host/source/src/third_party/eclass-overlay' | sudo tee /build/reven/etc/portage/repos.conf
echo -e 'CHOST="x86_64-cros-linux-gnu"\nFEATURES="-buildpkg -collision-detect -force-mirror -getbinpkg -protect-owned -sandbox -splitdebug -usersandbox"\nGENTOO_MIRRORS="https://storage.googleapis.com/chromeos-mirror/gentoo"\nPORTDIR="/var/cache"\nMAKEOPTS="--jobs 2"\nEMERGE_DEFAULT_OPTS="--jobs 2"\nUSE="-hardened -pam"' | sudo tee /build/reven/etc/portage/make.conf
echo -e 'sys-devel/gcc -multilib' | sudo tee /build/reven/etc/portage/profile/package.use.force
echo -e 'chronos ALL=(ALL) NOPASSWD: ALL' | sudo tee /build/reven/etc/sudoers.d/95_cros_base
CHROMIUMOS_BUILD
CHROOT_USER

mount -t proc none /home/temp/build_env/chromiumos/out/build/reven/proc
mount --bind -o ro /sys /home/temp/build_env/chromiumos/out/build/reven/sys
mount --make-slave /home/temp/build_env/chromiumos/out/build/reven/sys
mount --bind /dev /home/temp/build_env/chromiumos/out/build/reven/dev
mount --make-slave /home/temp/build_env/chromiumos/out/build/reven/dev
mount --bind /dev/pts /home/temp/build_env/chromiumos/out/build/reven/dev/pts
mount --make-slave /home/temp/build_env/chromiumos/out/build/reven/dev/pts
mount -t tmpfs -o mode=1777 none /home/temp/build_env/chromiumos/out/build/reven/dev/shm
mount -t tmpfs none /home/temp/build_env/chromiumos/out/build/reven/tmp

echo 'nameserver 8.8.8.8' > /home/temp/build_env/chromiumos/out/build/reven/etc/resolv.conf
cat >/home/temp/build_env/chromiumos/out/build/reven/init <<'FINALIZE'
#!/bin/bash

set -e

sudo emerge --nodeps sys-devel/binutils dev-libs/gmp dev-libs/mpfr dev-libs/mpc dev-libs/libffi sys-devel/gcc
sudo emerge --nodeps dev-build/libtool
sudo ln -sf gcc /usr/bin/cc
FINALIZE
chmod 0755 /home/temp/build_env/chromiumos/out/build/reven/init
chroot --userspec=1000:1000 /home/temp/build_env/chromiumos/out/build/reven /init
rm /home/temp/build_env/chromiumos/out/build/reven/etc/resolv.conf

umount /home/temp/build_env/chromiumos/out/build/reven/tmp
umount /home/temp/build_env/chromiumos/out/build/reven/dev/shm
umount /home/temp/build_env/chromiumos/out/build/reven/dev/pts
umount /home/temp/build_env/chromiumos/out/build/reven/dev
umount /home/temp/build_env/chromiumos/out/build/reven/sys
umount /home/temp/build_env/chromiumos/out/build/reven/proc
CHROOT_INIT
chmod 0755 ./chroot/init

cat >./chroot/bootstrap<<BOOTSTRAP
set -e
mount --bind ./chroot ./chroot
mount -t proc none ./chroot/proc
mount --bind -o ro /sys ./chroot/sys
mount --bind /dev ./chroot/dev
mount --bind /dev/pts ./chroot/dev/pts
mount -t tmpfs -o mode=1777 none ./chroot/dev/shm
mkdir ./chroot/old
cd chroot
pivot_root . ./old
PATH=/usr/sbin:/usr/bin:/sbin:/bin exec env -i chroot . bash -c "umount -l /old && /init"
BOOTSTRAP
chmod 0755 ./chroot/bootstrap
unshare --mount-proc --fork ./chroot/bootstrap

rm -f ./chromiumos_stage3_$(echo ${chromiumos_short_version} | tr '[A-Z]' '[a-z]')_$(date +"%Y%m%d").tar.gz
tar zcf ./chromiumos_stage3_$(echo ${chromiumos_short_version} | tr '[A-Z]' '[a-z]')_$(date +"%Y%m%d").tar.gz -C ./chroot/home/temp/build_env/chromiumos/out/build/reven .
chown ${SUDO_UID}:$(id -g ${SUDO_UID}) ./chromiumos_stage3_$(echo ${chromiumos_short_version} | tr '[A-Z]' '[a-z]')_$(date +"%Y%m%d").tar.gz

