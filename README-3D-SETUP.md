# 3D workspace setup

This repository declares Three.js as a project dependency and provisions Blender automatically in GitHub Codespaces.

## Blender persistence

The devcontainer runs `.devcontainer/setup-blender.sh` during Codespace creation and startup.

- It uses the official Blender 5.3.0 Linux x86_64 release.
- It checks for the installed Blender binary first and downloads/extracts it only if it is missing.
- It sets `/usr/local/bin/blender` to the provisioned Blender binary, so the system package version does not take precedence.
- The Blender binary lives under `/opt/blender-5.3.0-linux-x64` in the Codespace environment.
- Stop and restart the same Codespace to retain its disk and installed binary. Do not delete the Codespace.
- If a Codespace is rebuilt from scratch, the devcontainer automatically provisions Blender again; no manual terminal installation is intended.

This is persistent Codespace provisioning, not storage of the 388 MB Blender application binary in the Git repository itself. A deleted Codespace's machine disk cannot be preserved by Git.

## Three.js

The project declares Three.js in `package.json`. The devcontainer runs `npm install` when the Codespace is created.

Verify with:

```bash
npm run check:three
```

## Blender verification

```bash
blender --version
```

## Important limits

This configuration provisions the Blender command-line application. It does not guarantee GPU acceleration, a graphical desktop, or a live Blender MCP connection. Codespaces compute resources and quotas depend on the selected machine type and account.
