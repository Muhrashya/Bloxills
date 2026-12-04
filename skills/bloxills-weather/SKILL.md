---
name: bloxills-weather
description: >-
  Complete Roblox dynamic weather and environmental simulation skill covering
  rain, thunderstorms & lightning, snow/blizzards, fog banks, sandstorms,
  `Workspace.GlobalWind`, indoor shelter raycast occlusion, wet surface
  transitions, server-authoritative weather clocks, and 60 FPS camera-local
  client particle volumes. Use for any Roblox weather, storm, wind, or dynamic
  environment task.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Weather — Dynamic Environments at 60 FPS

Map-wide rain parts lag servers and crash phones. Production Roblox weather combines a **tiny server-synced weather state machine** with **zero-lag camera-local client volumes**, `Workspace.GlobalWind`, smooth `Atmosphere`/`Clouds` shifts, and spatial audio!

---

## 1. Server-Client Architecture (Synced Across Late Joiners)

1. **Server Owns State ONLY** (zero server particles!):
   - Store current weather attributes directly on `ReplicatedStorage` (or `Workspace`):
     - `WeatherState: string` (`"Clear"`, `"Overcast"`, `"Rain"`, `"Thunderstorm"`, `"Snow"`, `"Sandstorm"`, `"Fog"`)
     - `WeatherIntensity: number` (`0.0 – 1.0`)
     - `WeatherStartedAt: number` (`workspace:GetServerTimeNow()`)
     - `WindVector: Vector3` (also applied to `Workspace.GlobalWind`)
   - Late-joining players read attributes immediately on join and smoothly blend into the live weather within 0.5s.
   - For **gameplay-affecting weather** (e.g., lightning strikes that deal damage, blizzard cold tick, wind push on projectiles, or rare "Storm-Only" simulator fish/pets/bosses): server runs authoritative strike/spawn timers and notifies clients of exact strike coordinates `0.8s` ahead so clients play telegraph VFX + flash + delayed thunder!

---

## 2. Camera-Local 60 FPS Precipitation Volume (Client)

NEVER cover a 2,000-stud map with rain emitters!
- Spawn ONE invisible, non-collidable `Part` (`Size = Vector3.new(90, 2, 90)`, `Anchored = true`, `CanCollide/CanQuery/CanTouch = false`) parented inside `workspace.CurrentCamera` (or `ClientWeather`).
- Every `PreRender` (or throttled `15 Hz`), snap it above and slightly ahead of the camera:
  `volumePart.CFrame = CFrame.new(camPos + camLookFlat * 18 + Vector3.new(0, 38, 0))`
- **Indoor Shelter Detection**: Cast 3–5 upward `Workspace:Raycast`s (`Vector3.new(0, 45, 0)`) from player head & camera.
  - When **indoors/under roof**: keep rain visible outside windows by moving emitter outside OR smoothly muffle exterior rain audio (`AudioEqualizer` low-pass drop!) and disable camera lens water-droplet overlay.
  - Disable/pause precipitation automatically if the player enters an underground/interior lighting zone!

---

## 3. Weather State Recipes

| Weather | `Clouds` (`Cover`/`Density`) | `Atmosphere` (`Density`/`Haze`) | `Workspace.GlobalWind` | Particle & Sensory Craft |
| :--- | :---: | :---: | :---: | :--- |
| **Clear** | `0.25 / 0.35` | `0.22 / 0.8` | `(4, 0, 2)` | Warm sunlight, drifting light dust motes/pollen |
| **Overcast** | `0.78 / 0.70` | `0.36 / 1.8` | `(10, 0, 6)` | Cool `ColorCorrection` saturation `-0.1`, dimmed `Brightness` |
| **Rain** | `0.88 / 0.82` | `0.44 / 2.4` | `(16, 0, 8)` | Fast stretched vertical streaks (`Orientation = VelocityParallel`, `Speed = 95–130`) + sparse ground splash ripples near camera + ambient rain loop |
| **Thunderstorm** | `0.96 / 0.95` | `0.54 / 3.0` | `(28, 0, 14)` | Heavy angled rain + procedural jagged `Beam` lightning bolts + brief `Lighting.Brightness` & `ExposureCompensation` flash (`0.08s → double-flicker`) + distance-delayed thunder SFX (`delay = distance / 340`!) |
| **Snow / Blizzard** | `0.82 / 0.75` | `0.50 / 2.6` | `(12–35, 0, 8)` | Soft round snowflakes (`Drag = 2.5`, gentle `Speed = 8–18`, wind sway via `GlobalWind` + `WindAffectsDrag = true`!) + frosty screen edge vignette |
| **Sandstorm** | `0.65 / 0.85` | `0.68 / 3.8` | `(40, 2, 12)` | Warm ochre `Atmosphere.Color (#D9A25F)` + fast horizontal drifting sand sheets + howling wind loop |

---

## 4. Wet Surfaces & Wind Interaction
- **`WindAffectsDrag = true`**: Enable on rain, snow, embers, and falling leaf `ParticleEmitter`s so they automatically react dynamically to `Workspace.GlobalWind`!
- **Terrain Grass & Dynamic Clouds**: `Workspace.GlobalWind` natively animates Terrain grass blades and `Terrain.Clouds` velocity for free.
- **Wet Sheen Trick**: For realistic rain zones, swap outdoor road/stone `MaterialVariant` or tween subtle `Roughness` / wet puddle `Decal` transparency (`1 → 0.35`) over 10 seconds as rain starts, and dry back out over 20 seconds when rain stops!
- **Settings Toggle**: Always honor a player's **"Reduced Weather / VFX"** toggle (cuts precipitation rate by 65% and disables lightning screen flashes for photosensitivity accessibility!).
