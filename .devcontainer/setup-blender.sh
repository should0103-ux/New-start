#!/usr/bin/env bash
set -euo pipefail

VERSION="5.3.0"
ARCHIVE="blender-${VERSION}-linux-x64.tar.xz"
INSTALL_DIR="/opt/blender-${VERSION}-linux-x64"
BIN_DIR="/usr/local/bin"

if [ "$(uname -m)" != "x86_64" ]; then
  echo "Unsupported architecture for this pinned Linux archive: $(uname -m)"
  exit 1
fi

if [ ! -x "$INSTALL_DIR/blender" ]; then
  echo "Provisioning Blender $VERSION (only if not already present)..."
  mkdir -p /tmp/blender-download
  curl -fL --retry 3 "https://download.blender.org/release/Blender5.3/$ARCHIVE" -o "/tmp/blender-download/$ARCHIVE"
  sudo tar -xJf "/tmp/blender-download/$ARCHIVE" -C /opt
fi

sudo ln -sfn "$INSTALL_DIR/blender" "$BIN_DIR/blender"
hash -r

echo "Blender provisioned:"
"$BIN_DIR/blender" --version | head -n 1
