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

# Bundle both Python application packages into the live filesystem.
SOURCE_SUITE="$ROOT/../../luna_suite"
TARGET_SUITE="$ROOT/config/includes.chroot/opt/aurelia/luna_suite"
SOURCE_AI="$ROOT/../../ai_core"
TARGET_AI="$ROOT/config/includes.chroot/opt/aurelia/ai_core"
for pair in "$SOURCE_SUITE:mission_control.py:$TARGET_SUITE" "$SOURCE_AI:runtime.py:$TARGET_AI"; do
  IFS=: read -r source marker target <<< "$pair"
  if [[ ! -f "$source/$marker" ]]; then
    echo "Required AURÉLIA package file not found: $source/$marker" >&2
    exit 1
  fi
  mkdir -p "$(dirname "$target")"
  rm -rf "$target"
  cp -a "$source" "$target"
done
test -f "$TARGET_SUITE/__init__.py"
test -f "$TARGET_AI/__init__.py"
echo "Bundled LUNA and AURÉLIA AI packages into live filesystem."
chmod +x "$ROOT/config/includes.chroot/usr/local/bin/luna-assistant"
chmod +x "$ROOT/config/includes.chroot/usr/local/bin/aurelia-gallery"
# XFCE requires desktop launchers copied into the user Desktop to be trusted.
GALLERY_DESKTOP="$ROOT/config/includes.chroot/etc/skel/Desktop/AURELIA-Gallery.desktop"
GALLERY_MENU="$ROOT/config/includes.chroot/usr/share/applications/aurelia-gallery.desktop"
for entry in "$GALLERY_DESKTOP" "$GALLERY_MENU"; do
  if [[ ! -f "$entry" ]]; then
    echo "AURÉLIA Gallery desktop entry is missing: $entry" >&2
    exit 1
  fi
done
chmod 0755 "$GALLERY_DESKTOP"
chmod 0644 "$GALLERY_MENU"
GALLERY_SOURCE="$ROOT/../../assets/gallery"
GALLERY_TARGET="$ROOT/config/includes.chroot/usr/share/backgrounds/aurelia"
mkdir -p "$GALLERY_TARGET"
if [[ -d "$GALLERY_SOURCE" ]]; then
  shopt -s nullglob
  for image in "$GALLERY_SOURCE"/*.jpg "$GALLERY_SOURCE"/*.jpeg "$GALLERY_SOURCE"/*.png "$GALLERY_SOURCE"/*.webp "$GALLERY_SOURCE"/*.bmp "$GALLERY_SOURCE"/*.gif "$GALLERY_SOURCE"/*.svg; do
    cp -f "$image" "$GALLERY_TARGET/"
  done
fi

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
