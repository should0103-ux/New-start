# 3D workspace setup

This repository now declares Three.js as a project dependency. The dependency declaration is persistent in Git; installed `node_modules` is environment-specific and is not stored in Git.

## GitHub Codespaces

Create a Codespace for this repository. The devcontainer runs `npm install` once when the Codespace is created. Stop and restart the same Codespace to preserve its workspace and installed packages; do not delete/recreate it. If you create a new Codespace, dependencies must be installed again.

Verify with:

```bash
npm run check:three
```

## Important limits

Three.js is a JavaScript 3D rendering library, not a replacement for Blender. Codespaces compute resources and GPU availability depend on the selected machine type and account billing/quota. This repository configuration does not itself create or start a Codespace.
