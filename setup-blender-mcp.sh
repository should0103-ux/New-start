#!/usr/bin/env bash
set -euo pipefail

echo "=== Checking Blender ==="
if ! command -v blender >/dev/null 2>&1; then
  echo "ERROR: Blender is not on PATH. Open the existing Codespace terminal and check the Blender install first."
  exit 1
fi
blender --version | head -n 1

echo "=== Installing uv (official installer) ==="
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi
if ! command -v uvx >/dev/null 2>&1; then
  echo "ERROR: uvx was not found after installing uv. Restart the terminal and run this script again."
  exit 1
fi

echo "=== Installing Blender MCP add-on ==="
uvx mcp-for-blender install-addon

echo
echo "=== Blender Agent Skills compatibility ==="
BLENDER_VERSION="$(blender --version | head -n 1 | awk '{print $2}')"
MAJOR="$(echo "$BLENDER_VERSION" | cut -d. -f1)"
MINOR="$(echo "$BLENDER_VERSION" | cut -d. -f2)"
if [ "$MAJOR" -gt 5 ] || { [ "$MAJOR" -eq 5 ] && [ "$MINOR" -ge 2 ]; }; then
  if [ ! -d "$HOME/blender-skills" ]; then
    git clone --depth 1 https://github.com/EL4CTEO/blender-skills "$HOME/blender-skills"
  fi
  "$HOME/blender-skills/install/install.sh" --agent all
  echo "Blender Agent Skills installed."
else
  echo "SKIPPED: EL4CTEO/blender-skills requires Blender 5.2 LTS or newer."
  echo "Your current Blender is $BLENDER_VERSION. The skill files are not being installed as compatible tools."
fi

echo
echo "SETUP SCRIPT FINISHED."
echo "This installs the MCP add-on files; it does NOT prove a live MCP connection."
echo "A running Blender instance with the add-on enabled is still required for live control."
