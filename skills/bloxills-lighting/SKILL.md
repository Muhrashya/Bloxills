---
name: bloxills-lighting
description: >-
  Roblox Unified Lighting, Atmosphere, and Color Grading skill. Covers
  `Lighting.LightingStyle`, `PrioritizeLightingQuality`, `LightAttenuationMode`,
  `Atmosphere`, `Sky` & `Clouds`,
  `ColorCorrectionEffect`/`BloomEffect`/`SunRays`/`DepthOfField`, genre presets,
  and smooth zone transitions.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Lighting — Unified Lighting, Atmosphere & Color Grading

Lighting & color grading is the single highest-ROI visual upgrade in Roblox Studio — taking a scene from "2016 default baseplate" to front-page polish in minutes.

---

## 1. Use 2026 Unified Lighting (NEVER Deprecated `Technology`)

`Lighting.Technology` (`Future`/`ShadowMap`/`Voxel`) is deprecated. Configure **Unified Lighting** via two properties:

| Property | Values | When to Use |
| :--- | :--- | :--- |
| **`Lighting.LightingStyle`** | `Enum.LightingStyle.Realistic` | PBR realism, dramatic local shadows (`PointLight`/`SpotLight`/`SurfaceLight`), horror, sci-fi, architectural interiors, anime night cities |
| | `Enum.LightingStyle.Soft` | Vibrant stylized/stud simulators, bright daytime casual/obby games, soft diffuse shading, peak mobile FPS |
| **`Lighting.PrioritizeLightingQuality`** | `true` | Lighting IS the atmosphere (horror, cyberpunk, realistic showcase) — engine preserves lighting fidelity over draw distance on lower devices |
| | `false` | Mass-market mobile games where maintaining 60 FPS draw distance beats local specular detail |
| **`Lighting.LightAttenuationMode`** | `Legacy` / `Realistic` | Controls how `PointLight` and `SpotLight` intensity falls off over distance (always visually compare before switching an existing map!) |

---

## 2. The 6-Layer Lighting & Color Grading Stack

Never tweak `Brightness` in isolation. Harmonize **all 6 layers** (exact ready-to-paste Luau presets for 6 genres in [references/grading-presets.md](./references/grading-presets.md)):

1. **Global Sun & Bounce (`Lighting`)**:
   - **`ClockTime`** (`0–24`) & **`GeographicLatitude`**: Avoid boring straight-overhead noon (`12:00`, flat dead shadows!). Aim for **`9.5–10.8`** (crisp bright morning) or **`14.5–16.8`** (rich angled sunlight / golden hour) for dynamic shadow shapes!
   - **`Ambient`** vs **`OutdoorAmbient`**: Keep `Ambient` cool/deep (tinted shadow fill — e.g., cool blue-slate `#485870` outdoors so shadows aren't muddy gray!) and `OutdoorAmbient` balanced to the sky bounce.
   - **`EnvironmentDiffuseScale` (`0.5–1.0`) & `EnvironmentSpecularScale` (`0.5–1.0`)**: MUST be non-zero for PBR metals (`SurfaceAppearance` gold/steel) to reflect the `Sky` instead of looking dull black!
   - **`ExposureCompensation`** (`-0.5 to +0.4`): Final global exposure dial after balancing lights.
2. **Atmospheric Depth (`Atmosphere`)**:
   - **`Density` (`0.22–0.55`)**: Creates aerial perspective so distant biomes/mountains softly fade into the sky instead of popping out flatly.
   - **`Offset` (`0–0.4`)**: Pushes fog farther from camera so near gameplay stays razor-sharp.
   - **`Color` & `Decay`**: Match `Color` to horizon sky tint; warm `Decay` at sunset, cool cyan `Decay` at midday, deep indigo `Decay` at night.
   - **`Glare` (`0–0.6`) & `Haze` (`0–3.0`)**: Subtle sunlit horizon bloom (`Haze > 0` requires `Density > 0` to read!).
3. **Sky & Volumetric Clouds (`Sky` + `Terrain.Clouds`)**:
   - Pair a cohesive high-res custom `Sky` (or crisp stylized skybox matching your palette) with `Terrain.Clouds` (`Cover`, `Density`, `Color`) — never leave mismatched photo clouds over a cartoon stud map.
4. **Color Grading (`ColorCorrectionEffect`)**:
   - **`Contrast` (`0.05–0.22`)**: Adds crisp punch without crushing blacks.
   - **`Saturation` (`0.08–0.30` stylized / `-0.25 to +0.05` moody/horror)**: Controls emotional energy.
   - **`TintColor`**: Subtle grading cast (warm `#FFF6EB` golden, crisp `#F2F8FF` clean daytime, eerie `#DCE8F0` overcast horror). NEVER extreme neon tints that ruin skin/UI tones!
5. **Selective Glow (`BloomEffect`)**:
   - **Golden Rule**: Keep **`Threshold = 1.0 – 1.8`** and **`Intensity = 0.25 – 0.65`**, **`Size = 16 – 28`**. Setting `Threshold < 0.9` turns sunny white surfaces and grass into a blinding radioactive haze!
6. **God Rays & Focus (`SunRaysEffect` + `DepthOfFieldEffect`)**:
   - **`SunRaysEffect`**: Restrained (`Intensity = 0.04–0.12`, `Spread = 0.4–0.7`) for cinematic shafts through trees/arches.
   - **`DepthOfFieldEffect`**: Keep `InFocusRadius` generous (`>= 45–80`) during gameplay (tight DoF only for menus, NPC dialogue, or gacha reveals!).

---

## 3. Smooth Zone & Time-of-Day Grading Transitions

Never snap `Lighting` properties instantaneously when a player enters a cave, biome, or boss arena!
- Define named **Lighting Profile Tables** (`Forest`, `Savanna`, `Desert`, `Cave`, `BossArena`).
- Detect player zone client-side (spatial zone bounds / `GetPartBoundsInBox` / biome index) and **tween** `Lighting`, `Atmosphere`, `ColorCorrectionEffect` (or `ColorGradingEffect`), and `BloomEffect` smoothly over **`1.2 – 2.0 seconds`** (`Quad Out`).
- **Zero-Traffic Day/Night Cycle**: Compute `Lighting.ClockTime` locally on every client from **`workspace:GetServerTimeNow()`** (`(workspace:GetServerTimeNow() / DAY_LEN_SEC * 24) % 24`) instead of replicating `ClockTime` from the server every `Heartbeat`!
- Keep **Player-Side Brightness Safety**: Even in Horror games, ensure dark zones stay playable on dim phone screens (use cool moonlit ambient rim fill + player flashlight/lantern contrast rather than literal `#000000` pitch black!).
