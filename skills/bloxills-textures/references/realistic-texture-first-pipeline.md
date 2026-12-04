# Realistic Texture-First Pipeline & VFX Texture Authoring Guide

---

## 1. Studio Look-Dev Swatch Script (Verify Materials BEFORE Building the Map!)

Always test newly generated/uploaded `MaterialVariant`s and `SurfaceAppearance` maps on a quick swatch rig under `LightingStyle = Realistic` so you catch plastic sheen, wrong `StudsPerTile`, or dark metals in 10 seconds instead of after building 500 parts:

```lua
--!strict
local Lighting = game:GetService("Lighting")
local MaterialService = game:GetService("MaterialService")

local function createLookDevSwatch(materialNames: { { Base: Enum.Material, Variant: string } }, origin: Vector3)
	-- Ensure PBR reflections actually render!
	Lighting.LightingStyle = Enum.LightingStyle.Realistic
	Lighting.EnvironmentDiffuseScale = 0.9
	Lighting.EnvironmentSpecularScale = 0.95

	local folder = Instance.new("Folder")
	folder.Name = "_LookDevSwatch"
	folder.Parent = workspace

	for i, entry in materialNames do
		local x = (i - 1) * 9
		-- Flat wall tile (checks tiling & roughness sheen at grazing angle)
		local wall = Instance.new("Part")
		wall.Name = entry.Variant .. "_Wall"
		wall.Anchored = true
		wall.Size = Vector3.new(8, 8, 1)
		wall.CFrame = CFrame.new(origin + Vector3.new(x, 4, 0))
		wall.Material = entry.Base
		wall.MaterialVariant = entry.Variant
		wall.Parent = folder

		-- Sphere (checks specular highlight & OpenGL +Y normal response across all angles)
		local ball = Instance.new("Part")
		ball.Name = entry.Variant .. "_Sphere"
		ball.Shape = Enum.PartType.Ball
		ball.Anchored = true
		ball.Size = Vector3.new(4, 4, 4)
		ball.CFrame = CFrame.new(origin + Vector3.new(x, 2, 5))
		ball.Material = entry.Base
		ball.MaterialVariant = entry.Variant
		ball.Parent = folder
	end
end

return createLookDevSwatch
```

---

## 2. How to Make Realistic Roblox Materials (Checklist)

| Realism Killer (Amateur Mistake) | Pro Fix (Texture-First Realism) |
| :--- | :--- |
| Uniform shiny "wet clay" stone/wood | Bake micro-variation into **`RoughnessMap`** (pores `0.88–0.96`, worn tops `0.55–0.70`, damp spots `0.15–0.30`) |
| Obvious repeating grid tiles on floors/cliffs | Set **`MaterialVariant.MaterialPattern = Enum.MaterialPattern.Organic`** for rock, grass, dirt, concrete, sand, plaster |
| Dull black or grey steel/gold | Set **`Lighting.EnvironmentSpecularScale = 0.85–1.0`** + `MetalnessMap = 255` + crisp bright `Sky` |
| Flat sterile walls where floor meets wall | Layer subtle weathering **`Decal`s** (`ColorMapContent`, `Transparency = 0.45–0.75`): baseboard grime, moss seams, rain streaks, edge chips |
| Blurry floor next to razor-sharp weapon | Match **Texel Density** via `StudsPerTile` (`64–128 px/stud` world architecture; `256–512 px/stud` hero props) |
| Inverted / weird recessed bumps | Verify **OpenGL (`+Y` green)** Normal Maps — invert green channel if baked for DirectX (`-Y`)! |

---

## 3. Authoring Custom VFX Textures FIRST (Before Building VFX!)

NEVER ship default Roblox circle particles or solid opaque neon blocks when you want pro anime/realistic VFX. Author or generate (`generate_texture` / `upload_image` / `EditableImage`) these **6 essential transparent white-on-alpha VFX textures** FIRST:

| VFX Texture Asset | Resolution | Exact Design Specs | Used On |
| :--- | :---: | :--- | :--- |
| **1. Smear Brushstroke Arc** | `512×512` | Curved crescent band: razor-sharp bright leading edge, broken dry-brush streaks tapering on trailing edge, pure `#FFFFFF` with smooth alpha fade to `0` at tips | Crescent Smear `MeshPart`, Weapon `Trail`, Slash `Beam` |
| **2. Smoke / Dust Flipbook (`Grid4x4`)** | `1024×1024` (`256px` cells) | 16 sequential frames: dense puff → expanding billowing curl → wispy breakup → full alpha dissolve (soft feathered edges!) | `ParticleEmitter` (`FlipbookLayout = Grid4x4`, `LightEmission = 0`) |
| **3. Fire / Explosion Flipbook (`Grid4x4`)** | `1024×1024` | 16 sequential frames: tight energetic tongues rising & tearing apart; bright core pixels + softer outer halo | `ParticleEmitter` (`FlipbookMode = OneShot`, `ColorSequence` yellow→orange→charcoal) |
| **4. Seamless Scrolling Noise / Plasma Strip** | `512×256` | Horizontally seamless (`X` wraps cleanly!) wispy streaks / lightning crackles / caustics, feathered top & bottom edges (`Y=0` & `Y=1` are `alpha=0`!) | `Beam` (`TextureSpeed = 2–6`), `ForceField` aura shells, energy trails |
| **5. Tapered Spark / Speed Streak** | `256×256` | Crisp elongated diamond/needle bright center with soft radial falloff (10% empty margin!) | `ParticleEmitter` (`Orientation = VelocityParallel`, `LightEmission = 1`) |
| **6. Ground Crack / Shockwave / Rune Decal** | `512×512` | High-contrast radial fracture lines (dark charcoal with subtle dust alpha) OR crisp geometric ring/runes (white on transparent) | Crater `Decal`, Boss AoE telegraph `SurfaceGui`, Magic circle |

### Golden VFX Texture Rule
- **Always paint in pure white (`#FFFFFF`) grayscale + alpha** (except dark dirt/cracks) so ONE uploaded texture tints into Fire, Ice, Lightning, Poison, Void, or Celestial Gold cleanly via `ColorSequence`!
- **Always keep an 8–12% transparent border** around sprite/particle edges so bilinear filtering never bleeds hard box edges!
