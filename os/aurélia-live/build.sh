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

# Bundle the LUNA Python package into the live filesystem. The source lives
# at the repository root; live-build only includes files under includes.chroot.
SOURCE_SUITE="$ROOT/../../luna_suite"
TARGET_SUITE="$ROOT/config/includes.chroot/opt/aurelia/luna_suite"
if [[ ! -f "$SOURCE_SUITE/mission_control.py" ]]; then
  echo "LUNA source package not found at: $SOURCE_SUITE" >&2
  exit 1
fi
mkdir -p "$(dirname "$TARGET_SUITE")"
rm -rf "$TARGET_SUITE"
cp -a "$SOURCE_SUITE" "$TARGET_SUITE"
test -f "$TARGET_SUITE/__init__.py"
test -f "$TARGET_SUITE/mission_control.py"
echo "Bundled LUNA suite into live filesystem."

# Pin Debian 13 (trixie). The Ubuntu-packaged live-build on GitHub runners
# still generates the obsolete stable/updates security suite, so disable its
# automatic security source and add the current trixie-security suite through
# config/archives/debian-security.list.chroot instead.
#
# Explicitly select systemd as live-build's init system so it chooses the
# matching live-config backend instead of pulling in the SysVinit backend.
lb config \
  --ignore-system-defaults \
  --mode debian \
  --initramfs live-boot \
  --initsystem systemd \
  --distribution trixie \
  --security false \
  --apt-recommends false \
  --architectures amd64 \
  --linux-packages linux-image \
  --binary-images iso-hybrid \
  --mirror-bootstrap http://deb.debian.org/debian \
  --mirror-chroot http://deb.debian.org/debian \
  --mirror-binary http://deb.debian.org/debian \
  --archive-areas "main contrib non-free-firmware"

lb build
printf '\nBuild complete. Look for the generated *.iso in: %s\n' "$ROOT"
