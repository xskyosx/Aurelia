#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

pass() {
  printf 'PASS: %s\n' "$*"
}

command -v bash >/dev/null 2>&1 || fail "bash is required"
bash -n build.sh || fail "build.sh has a shell syntax error"
pass "build.sh shell syntax"

[[ -f ../../luna_suite/mission_control.py ]] || fail "LUNA suite source is missing"
[[ -f ../../ai_core/runtime.py ]] || fail "AURÉLIA AI core source is missing"
pass "LUNA and AI core source packages"

[[ -f config/includes.chroot/usr/local/bin/luna-assistant ]] || fail "luna-assistant launcher is missing"
[[ -f config/includes.chroot/usr/local/bin/aurelia-gallery ]] || fail "aurelia-gallery launcher is missing"
[[ -f config/includes.chroot/usr/share/applications/aurelia-gallery.desktop ]] || fail "Gallery applications-menu entry is missing"
[[ -f config/includes.chroot/etc/skel/Desktop/AURELIA-Gallery.desktop ]] || fail "Gallery desktop shortcut is missing"
pass "Gallery desktop and applications-menu entries"
pass "live-session launchers"

packages="config/package-lists/aurelia.list.chroot"
[[ -s "$packages" ]] || fail "AURÉLIA package list is missing or empty"
for package in live-boot live-config-systemd systemd-sysv task-xfce-desktop lightdm network-manager firefox-esr; do
  grep -Eq "^[[:space:]]*${package}[[:space:]]*$" "$packages" || fail "required package is absent: $package"
done
pass "required live-image packages"

# This first milestone is deliberately live-only. Keep installer/partitioning
# packages out until a separately reviewed installer design exists.
if grep -Eiq '^[[:space:]]*(calamares|debian-installer|partman|grub-installer)([[:space:]]|$)' "$packages"; then
  fail "installer or partitioning package found in the live-only image"
fi
pass "live-only safety guard"

printf '\nAURÉLIA OS preflight checks passed. This validates source/configuration only; it does not build or boot an ISO.\n'
