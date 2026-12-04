---
name: bloxills-vfx
description: >-
  Roblox VFX engineering skill covering Texture-First VFX authoring, smear
  effects (crescent meshes, animation smears, brushstroke trails), anime impact
  frames, afterimages, Glass refraction shockwaves, raycast craters/debris,
  procedural lightning, flipbooks, beams, auras, gacha reveals, elemental
  recipes, client pooling, and mobile budgets.
license: MIT
metadata:
  author: Bloxills
  version: "3.2.0"
---

# Bloxills VFX — Smear Effects, Pro VFX Craft & Texture-First Pipelines

Great Roblox VFX reads cleanly in **100ms**, looks hand-crafted rather than default round blobs, pairs frame-accurately with **`bloxills-animation`** & **`bloxills-sfx`**, and ALWAYS runs **100% client-side** from tiny server triggers.

---

## 1. Two Non-Negotiable Foundations

### Rule A — Texture-First VFX (NEVER Ship Default Particle Dots!)
Before spawning `ParticleEmitter`s, `Beam`s, `Trail`s, or `MeshPart`s, **author/prepare your VFX Texture Pack FIRST** (`bloxills-textures` / Studio MCP `generate_texture` / `upload_image`):
- **Paint pure white (`#FFFFFF`) on transparent background** so `ColorSequence` / `Beam.Color` tints ONE texture into fire, lightning, ice, void, or gold!
- **Feather outer 10% borders to `alpha = 0`** so particles never clip into ugly hard squares.
- **Core VFX Textures to Prepare First**: (1) **Smear brushstroke arc** (hard leading edge + streaky dry-brush tail), (2) **4×4 / 8×8 Flipbook sheets** (billowing smoke, fire tongues, stylized explosion, impact star), (3) **Seamless scrolling noise/plasma strip** (`Beam`/`Trail`), (4) **Elongated spark streak**, (5) **Radial shockwave ring & ground crack decal**.
- **Contrast Rule**: Stack **dark alpha-blended silhouettes** (`LightEmission = 0`: charcoal smoke, black anime ink core) **behind bright additive glow** (`LightEmission = 1`) — without dark contrast, bright effects wash out into invisible white mush in daylight!

### Rule B — Zero Server VFX
**NEVER spawn `ParticleEmitter`, `Beam`, `Trail`, `Explosion`, or cosmetic mesh tweens on the Server!**
- Server validates hit/ability/hatch and broadcasts a tiny `{ EffectId, OriginCFrame, Scale, Seed }` packet (`UnreliableRemoteEvent` / `Blink`) to clients within `<= 250 studs`.
- Clients pull from a local **VFX Object Pool**, scale counts by graphics tier / `ReducedVFX`, and clean up deterministically.

---

## 2. Mastering the Smear Effect (All 3 Roblox Techniques)

A **Smear Effect** bridges the huge visual gap between wind-up and follow-through frames during fast attacks, dashes, and swings so motion looks fluid, explosive, and anime/AAA-sharp instead of teleporting limbs:

| Smear Technique | How It Works in Roblox | When to Use |
| :--- | :--- | :--- |
| **1. 3D Curved Crescent Smear Mesh** | Spawn a tapered curved arc `MeshPart` (or arched `Beam` pair) textured with a **painted brushstroke smear alpha** on the swing plane (`hrp.CFrame * swingTilt`). Sweep rotation + squash-stretch `Scale` over **`0.08–0.16s` (`Exponential Out`)** with a **2-shell stack**: blazing white core (`LightEmission = 1`) + wider colored/dark-ink outer smear (`LightEmission = 0`). | Sword slashes, anime sweeps, uppercuts, heavy finishers, projectile slash waves |
| **2. Animation Motion Smear Frame** | On the **1–3 fastest peak swing frames** (`SmearStart` → `SmearEnd` marker, `0.033–0.05s`), briefly stretch the weapon/arm along the swing tangent OR reveal a fanned multi-blade smear mesh welded to the grip, then snap cleanly back on follow-through (`bloxills-animation`). | Fast R6/R15 punches, kicks, katana draws, cartoon hammer slams |
| **3. Multi-Ribbon Brushstroke `Trail`** | Place `Tip`, `Mid`, and `Base` `Attachment`s along the weapon with layered `Trail`s (`FaceCamera = false`, `Lifetime = 0.08–0.15`, `MinLength = 0.05`, custom brushstroke `TextureContent`, `TextureMode = Stretch`, `WidthScale` tapering `1 → 0`): crisp inner neon core + wide translucent ink/elemental outer ribbon! | Continuous M1 combos, spinning spears, flying arrows, dash ribbons |

---

## 3. Pro Effects Encyclopedia (15+ Signature Roblox Effects)

Full Luau builders & property tables in [references/pro-effects-encyclopedia.md](./references/pro-effects-encyclopedia.md) and [references/vfx-recipes.md](./references/vfx-recipes.md):

| Effect Category | How to Build It Right in Roblox |
| :--- | :--- |
| **Anime Impact Frames (Sakuga)** | `0.033–0.06s` high-contrast flash (`ColorCorrectionEffect` `Contrast = 1.6`, `Saturation = -1` or inverted dark tint) + target silhouette `Highlight` + radial speed-line `ScreenGui` + hitstop (`bloxills-animation`) + BGM duck (`bloxills-sfx`) |
| **Afterimage / Flash-Step Ghosts** | Clone character limbs as anchored non-collidable silhouettes (or translucent `Highlight` ghosts) tinted along a color gradient fading over `0.25–0.40s` during dashes/Sandevistan moves |
| **Glass-Refraction Shockwave / Distortion** | Expanding sphere with **`Material = Enum.Material.Glass`, `Transparency = 0.92–0.96`** bends background light cleanly (no custom shaders needed!) — stack with expanding torus ring mesh & dust |
| **Ground Cracks, Craters & Debris** | `Workspace:Raycast` down to sample exact **`hitPart.Material` & `hitPart.Color`**, spawn outward-tilted ring of matching wedges + rising gravity debris + ground crack `Decal` + sink smoothly into ground after `3–5s` |
| **Black-Core / Colored-Rim Energy & Auras** | Stack a **dark opaque inner core** (`LightEmission = 0`, deep black/indigo) inside a **bright additive outer shell** (`ForceField` with scrolling noise texture + `LightEmission = 1` rising wisps) = authentic Jujutsu/Anime aura! |
| **Procedural Jagged Lightning Arcs** | Midpoint-displaced chain of `Attachment`s linked by jagged `Beam`s re-randomized at `25–30 Hz` + branching micro-arcs + velocity-parallel electric sparks + flickering `PointLight` |
| **Flipbook Erosion (Fire / Smoke / Explosions)** | `ParticleEmitter` with `FlipbookLayout = Grid4x4` or `Grid8x8`, `FlipbookMode = OneShot`, `FlipbookStartRandom = true` — painterly evolving flames, rolling dark-rimmed dust, and crisp cartoon/realistic bursts |
| **Beams / Kamehameha / Lasers** | 3-layer stacked `Beam`s (`Core` blazing white + `Swirl` fast-scrolling plasma `TextureSpeed = 4` + `OuterGlow` soft wide halo) + expanding spiral rings + muzzle flare + hit scorch decal |
| **Magic Circles & Boss AoE Telegraphs** | Counter-rotating dual rune `Decal`/`SurfaceGui` rings + expanding inner fill circle matching exact server wind-up duration so players clearly read dodge windows |
| **Vortex / Tornado / Black-Hole Pull** | Helical orbiting `Beam` ribbons + inward-accelerating streak particles + floating debris chunks orbiting a center pivot |
| **Gacha / Egg / Level-Up Dopamine** | Radial edge vignette + black silhouette tension + inward sparks + `0.06s` silence beat → radial star flare (`LightEmission = 1`) + colorful tumbling confetti (`LightEmission = 0.15`) + rarity aura! |
| **Status Overlays (Burn/Freeze/Poison/Shock)** | Pooled lightweight `Attachment` rigs attached to `UpperTorso`/`Torso` + subtle `Highlight` tint — ALWAYS detached cleanly on `Humanoid.Died` / `CharacterRemoving`! |

---

## 4. Mobile & Graphics-Tier Performance Budgets

Respect `UserSettings():GetService("UserGameSettings").SavedQualityLevel` AND expose a **"Reduced VFX"** toggle:

| Graphics Tier | Emit Multiplier | Max Active Particles | Dynamic `PointLight`s |
| :--- | :---: | :---: | :---: |
| **Low / Mobile / Reduced VFX** | `0.35×` | `<= 150` | Hero events only (`Shadows = false`) |
| **Medium (Levels 4–6)** | `0.70×` | `<= 350` | Moderate (`Shadows = false`) |
| **High (Levels 7–10)** | `1.00×` | `<= 700` | Full (`Range <= 32`) |

- **CRITICAL**: Use **`emitter:Emit(count)`** for bursts (NEVER `Enabled = true; task.wait(); Enabled = false`).
- **CRITICAL**: Set `CanCollide = false`, `CanQuery = false`, `CanTouch = false`, `CastShadow = false`, `Anchored = true` on every cosmetic VFX part/mesh.
- **CRITICAL**: Keep `Lighting.BloomEffect.Threshold >= 1.1–1.5` so additive VFX pop without turning daytime maps neon-white.
