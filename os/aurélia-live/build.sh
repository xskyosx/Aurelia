#!/usr/bin/env bash
set -Eeuo pipefail

# Debian Live's lb build must run as root. Re-exec through sudo when the
# caller is an ordinary user (for example, GitHub Actions' hosted runner).
if [[ "${EUID}" -ne 0 ]]; then
  if ! command -v sudo >/dev/null 2>&1; then
    echo "Root privileges are required. Re-run with: sudo $0" >&2
    exit 1
  fi
  exec sudo -- bash "$0" "$@"
fi

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if ! command -v lb >/dev/null 2>&1; then
  echo "live-build (lb) is required. Install it with: sudo apt install live-build" >&2
  exit 1
fi

# Use Debian's moving stable suite for the development image. Pin a codename
# in this file before publishing a release image for reproducibility.
# Explicitly select Debian's kernel package so Ubuntu runner defaults cannot
# leak the Ubuntu-only linux-generic package into the Debian live image.
lb config \
  --distribution stable \
  --architectures amd64 \
  --linux-packages linux-image-amd64 \
  --binary-images iso-hybrid \
  --mirror-bootstrap http://deb.debian.org/debian \
  --mirror-chroot http://deb.debian.org/debian \
  --mirror-chroot-security http://security.debian.org/debian-security \
  --mirror-binary http://deb.debian.org/debian \
  --mirror-binary-security http://security.debian.org/debian-security \
  --archive-areas "main contrib non-free-firmware"

lb build
printf '\nBuild complete. Look for the generated *.iso in: %s\n' "$ROOT"
