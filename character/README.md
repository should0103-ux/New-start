# Anime male bust — procedural first pass

## Build
Run from the repository root in an environment with Blender 5.x installed:

```bash
blender --background --python character/build_character.py
```

Outputs:
- `output/anime_bust.blend`
- `output/anime_bust.png`

This generator builds a stylized clay-render bust with a tapered face, half-lidded eyes, layered hair, shirt, tie and blazer. It is a first procedural block-in, not a claim of 100% reference matching. The original reference image should be placed beside the project and used to tune proportions, hair silhouette, eye spacing and clothing folds.

## Why Modly is not installed in this Codespace
Modly is a desktop application designed for a user's Linux/Windows/macOS desktop and runs local AI inference using that machine's GPU. A headless Codespace is not a suitable substitute for a desktop GPU workstation. Use Modly on a supported desktop, export GLB/OBJ, then import the result into Blender for cleanup. Official install and hardware notes: https://www.modly3d.com/docs/install and https://www.modly3d.com/docs/requirements.
