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

command -v xorriso >/dev/null 2>&1 || fail "xorriso is required"
shopt -s nullglob
isos=( *.iso )
(("${#isos[@]}" == 1)) || fail "expected exactly one ISO in $ROOT; found ${#isos[@]}"
iso="${isos[0]}"
[[ -s "$iso" ]] || fail "ISO is empty: $iso"
pass "single non-empty ISO: $iso"

# xorriso's -find requires an explicit -exec action; -print is not a
# supported find action and causes xorriso to exit with status 5.
list_iso() {
  xorriso -indev "$iso" -find / -name "$1" -exec echo 2>/dev/null
}

filesystem="$(list_iso filesystem.squashfs)" || fail "xorriso could not search the ISO for filesystem.squashfs"
[[ -n "$filesystem" ]] || fail "live root filesystem (filesystem.squashfs) is missing"
pass "live root filesystem present"

kernel="$(list_iso vmlinuz)" || fail "xorriso could not search the ISO for vmlinuz"
[[ -n "$kernel" ]] || fail "Linux kernel (vmlinuz) is missing"
pass "Linux kernel present"

initrd="$(list_iso initrd.img)" || fail "xorriso could not search the ISO for initrd.img"
[[ -n "$initrd" ]] || fail "initramfs (initrd.img) is missing"
pass "initramfs present"

boot_report="$(xorriso -indev "$iso" -report_el_torito plain 2>&1)" || fail "xorriso could not read El Torito boot metadata"
printf '%s\n' "$boot_report"
grep -Eiq 'El Torito|Boot catalog' <<< "$boot_report" || fail "El Torito boot catalog was not reported"
grep -Eiq 'boot img|boot image|isolinux|efi' <<< "$boot_report" || fail "no BIOS/UEFI boot image was reported"
pass "El Torito boot metadata present"

sha256sum "$iso" | tee SHA256SUMS
pass "SHA-256 checksum written to SHA256SUMS"

printf '\nISO structural checks passed. This does not prove the image boots in a virtual machine or on physical hardware.\n'
