#!/usr/bin/env bash
# Run on Raspberry Pi OS, not on a Mac or inside the ML container.
set -euo pipefail
case "${1:-}" in
  ""|--picamera2) ;;
  *) echo "Usage: bash camera/setup.sh [--picamera2]" >&2; exit 2 ;;
esac
if [[ ! -f /etc/os-release ]] || ! command -v apt-get >/dev/null; then
  echo "Run this script on Raspberry Pi OS." >&2
  exit 1
fi
packages=(python3-opencv python3-numpy python3-venv)
if [[ "${1:-}" == --picamera2 ]]; then
  packages+=(python3-picamera2)
fi
sudo apt-get update
sudo apt-get install -y "${packages[@]}"
python3 -c "import cv2, numpy; print('Pi image-processing libraries ready')"
if [[ "${1:-}" == --picamera2 ]]; then
  python3 -c "import picamera2; print('Picamera2 ready')"
fi
