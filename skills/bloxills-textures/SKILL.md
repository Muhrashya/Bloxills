---
name: bloxills-textures
description: >-
  Texture-First Roblox PBR material and VFX texture authoring skill. Always
  authors/registers PBR `MaterialVariant`, `SurfaceAppearance` (Albedo, OpenGL
  Normal, Roughness, Metalness), grime decals, and custom VFX textures (smear
  arcs, flipbooks, noise strips) FIRST before building maps, objects, or VFX
  for genuine realism or crisp stylized craft.
license: MIT
metadata:
  author: Bloxills
  version: "3.2.0"
---

# Bloxills Textures — Texture-First Realistic PBR & VFX Texture Craft

Why do most AI-built Roblox maps, props, and effects look cheap and plastic? Because geometry and particles get built first on bare `SmoothPlastic` and default white dots. **Build your Textures & Materials FIRST** — then every wall, prop, weapon, and VFX asset looks genuinely realistic (or razor-sharp stylized) from the moment it spawns!

---

## 1. The 5-Step Texture-First Realism Pipeline (ALWAYS Run First!)

Full look-dev workflow, weathering recipes, and VFX texture specs live in [references/realistic-texture-first-pipeline.md](./references/realistic-texture-first-pipeline.md) and [references/pbr-and-material-recipes.md](./references/pbr-and-material-recipes.md).

1. **Author / Generate the Material Palette BEFORE Building Geometry**:
   - Define the 5–8 core surfaces of the scene (`WeatheredStone`, `WetCobblestone`, `AgedOakPlanks`, `BrushedSteel`, `ForestLoam`, `StudGrass`) AND any required **VFX Textures** (smear brushstroke arcs, 4×4/8×8 smoke/fire flipbooks, scrolling plasma strips, crack decals).
   - **When Studio MCP is active**: Use **`generate_material`** (full PBR `MaterialVariant`), **`generate_texture`** (unique `SurfaceAppearance` or VFX alpha textures), or **`upload_image`** (local PNGs → `rbxassetid://`) **FIRST** before calling `execute_luau` to build the world or VFX!
2. **Register Shared Assets Upfront**:
   - Register reusable world `MaterialVariant`s in **`MaterialService`** (works on Parts, MeshParts, AND Terrain!).
   - Store hero `SurfaceAppearance` templates in `ReplicatedStorage/Assets/Materials` and custom VFX texture IDs in `ReplicatedStorage/Assets/VfxTextures`.
3. **Calibrate Under Realistic Lighting IMMEDIATELY (`bloxills-lighting`)**:
   - Realistic PBR **cannot read** under flat lighting! Pair immediately with `Lighting.LightingStyle = Enum.LightingStyle.Realistic`, **`EnvironmentDiffuseScale = 0.8–1.0`**, **`EnvironmentSpecularScale = 0.8–1.0`**, and a cohesive `Sky` + `Atmosphere`.
   - Inspect a quick **Look-Dev Swatch** (1 wall + 1 metal sphere + 1 floor tile) to verify `StudsPerTile`, non-plastic Roughness, and metallic reflections before building the full map!
4. **Build Maps, Objects, Sculpted Meshes & VFX Using Those Real Materials**:
   - Assign `part.Material` + `part.MaterialVariant` (or `SurfaceAppearance` / VFX `TextureContent`) directly during construction.
5. **Break Tiling & Layer Realism Storytelling**:
   - Set **`MaterialPattern = Enum.MaterialPattern.Organic`** on natural surfaces (rock, grass, dirt, concrete, sand, plaster) to eliminate robotic grid tiling; reserve `Regular` for bricks, tiles, wood planks, and studs!
   - Layer subtle weathering `Decal`s (ground grime, corner moss, rain streaks, scorch marks, wet puddles, cracks at `Transparency = 0.35–0.75`) where surfaces meet!

---

## 2. Picking the Right Material System in Roblox

| System | Target Instances | Best For | Key Advantage |
| :--- | :--- | :--- | :--- |
| **`MaterialVariant`** (`MaterialService`) | `BasePart`, `MeshPart`, `Terrain` | Floors, walls, cliffs, stone, wood, grass, studs | Tiles cleanly via `StudsPerTile` + `Organic` anti-tiling across the whole map |
| **`SurfaceAppearance`** (child of `MeshPart`) | UV-mapped `MeshPart`s | Hero props, weapons, bosses, vehicles, trim sheets | Full 4-map PBR + `AlphaMode` (`Overlay`, `TintMask`, `Transparency`) |
| **`Texture` / `Decal`** (`ColorMapContent`) | Flat faces & seams | Weathering grime, puddles, cracks, signage, stripes | Fast layering & instant `Color3` tinting |
| **`EditableImage`** | `ImageLabel`, `SurfaceAppearance`, `MeshPart` | Runtime painting, dynamic damage/scorch marks, procedural noise/smears | Live pixel API (`WritePixelsBuffer`, `DrawCircle`, `DrawLine`) |

---

## 3. Realistic PBR Calibration Rules (Kill the "Wet Plastic" Look!)

1. **De-Lit Albedo (`ColorMap`)**: Keep darks at `sRGB 35–55` and brights at `sRGB 215–235` (NEVER pure `#000000` or `#FFFFFF`!). Bake zero directional shadows into Albedo — include only subtle **20–35% crevice AO**.
2. **High-Variation Roughness (`RoughnessMap` — #1 Realism Secret!)**: Flat single-value roughness looks like CGI plastic! Real stone/wood/metal has **micro-variation**: dusty crevices matte (`0.82–0.95`), worn edges smoother (`0.30–0.50`), wet puddle streaks glossy (`0.10–0.28`), brushed steel directional grain (`0.25–0.45`).
3. **Binary Metalness (`MetalnessMap`)**: Strictly `0` (dielectric: wood, rock, grass, paint, cloth) or `255` (raw metal: iron, gold, steel) — transition only on narrow chipped-paint edge-wear masks!
4. **OpenGL Normal (`NormalMap`)**: **`+Y` green channel ONLY**! Avoid overly noisy high-frequency normals that shimmer on mobile screens at distance.
5. **Unified Texel Density**: Keep neighboring assets matched (`64–128 px/stud` for architecture/terrain, `256–512 px/stud` for held weapons & hero props) so a razor-sharp prop never sits next to a blurry floor!

---

## 4. Custom VFX Texture & Stud Craft + Memory Budget

- **VFX Textures (Author BEFORE `bloxills-vfx`)**: Pure **white (`#FFFFFF`) on transparent alpha**, with outer **8–12% border feathered to `alpha = 0`** (prevents ugly square particle clipping!). Build custom Smear brushstroke arcs, 4×4/8×8 Flipbooks, and seamless scrolling noise strips!
- **Stylized / Stud Palettes**: Pair subtle stud `MaterialVariant`s (`StudsPerTile = 4`, `Roughness = 0.80–0.88`, `Metalness = 0`) with two-tone checkered tiles and darker cliff walls for razor-clean silhouette contrast.
- **2026 `*Content` & Mobile RAM**: Prefer `ColorMapContent` / `ImageContent` / `TextureContent` and `ResampleMode = Pixelated` for pixel art. Keep hero/trim textures `1024×1024`, standard props/flipbooks `512×512`, icons/studs `256×256` — total loaded texture RAM `< 250–350 MB` for mobile!
