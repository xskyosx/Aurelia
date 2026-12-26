#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if ! command -v lb >/dev/null 2>&1; then
  echo "live-build (lb) is required. Install it with: sudo apt install live-build" >&2
  exit 1
fi

# Use Debian's moving stable suite for the development image. Pin a codename
# in this file before publishing a release image for reproducibility.
lb config \
  --distribution stable \
  --architectures amd64 \
  --binary-images iso-hybrid \
  --archive-areas "main contrib non-free-firmware"

lb build
printf '\nBuild complete. Look for the generated *.iso in: %s\n' "$ROOT"
