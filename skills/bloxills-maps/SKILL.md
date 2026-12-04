---
name: bloxills-maps
description: >-
  Roblox map design and level architecture skill covering Stud/Voxel, Low-Poly,
  PBR, Anime, Horror, FPS, and Open-World aesthetics, avatar-calibrated stud
  metrics, greyboxing, spawn sightlines, modular kits, `StreamingEnabled`,
  `SLIM` LOD, Expanded Terrain, and collision hygiene.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Maps — Level Design, Architecture & World Craft

Players judge a Roblox experience within **3 seconds of spawning** by looking at the world around them. A great map communicates **where to go, what to interact with, and what exciting zone lies ahead** without a single wall of tutorial text.

---

## 1. The 3-Second Spawn Sightline Rule

Every spawn point MUST frame a **composed visual triangle** immediately in the player's starting camera frustum:
1. **Immediate Action (10–25 studs ahead)**: First core station (Shop awning, Training Bench, Starter Egg, Quest NPC) marked with a glowing ground trigger pad + crisp `BillboardGui`.
2. **Mid-Range Focal Hub (30–70 studs)**: Secondary loop anchors (`SELL`, `UPGRADES`, `LEADERBOARDS`, `UPDATE COUNTDOWN BOARD`, `INVITE FRIEND`) arranged in a clean semicircular plaza so players never hunt behind empty walls.
3. **Long-Range Aspirational Weenie / Landmark (100–400+ studs)**: A towering gate, glowing biome corridor (`AREA 1 FOREST → AREA 2 SAVANNA → AREA 3 DESERT`), mountain fortress, or floating boss island pulling the player forward!

---

## 2. Avatar-Calibrated Stud Metrics (Never Eye-Ball Scale!)

Roblox avatars are ~5.0–5.5 studs tall (R6 = 5 studs, R15 = ~5.2–6.0 studs) and walk at `16 studs/sec` (`JumpHeight = 7.2 studs`). Build EVERY map to strict grid metrics (full table in [references/scale-metrics-and-layouts.md](./references/scale-metrics-and-layouts.md)):

| Architectural Element | Recommended Dimension (Studs) | Why |
| :--- | :--- | :--- |
| **Modular Grid Snap** | `4` stud macro / `1` stud detail / `0.25` stud trim | Eliminates z-fighting & micro-gaps |
| **Standard Doorway** | `7 W × 10 H` (min `6 × 8`) | Prevents third-person camera clipping & layered-clothing snagging |
| **Corridor / Hallway** | `14–20 W × 14 H` (Horror: `9–12 W`) | Third-person camera needs lateral clearance |
| **Stair Step** | `1.0–1.2 H × 1.5–2.0 D` | Smooth humanoid climbing without stutter |
| **Jump Gap (Casual / Obby)** | `8–12` casual / `12–16` skill | At WalkSpeed `16`, standard horizontal jump spans ~`12–14` studs |
| **Shop Stall / Booth** | `12–16 W × 10–12 H × 8 D` | Readable overhead marquee + comfortable queue ring |
| **Biome Progression Corridor** | `45–75 W` terraced walls + stepped foliage | Keeps sightline focused forward while framing left/right milestones |

---

## 3. Six-Stage Map Production Pipeline (Texture-First!)

0. **Stage 0 — Texture & Material Palette FIRST (`bloxills-textures` + `bloxills-lighting`)**: Before placing final geometry, author/register your core `MaterialVariant` PBR packs (Albedo, OpenGL Normal, Roughness, Metalness; `MaterialPattern = Organic` for natural surfaces!) and verify them under Unified `LightingStyle` (`Realistic` vs `Soft`) so the map NEVER looks like raw `SmoothPlastic`!
1. **Stage 1 — Greybox & Flow Test**: Block out floors, walls, ramps, spawns, and landmarks using scale-accurate `Part`s. Playtest movement timings (`WalkSpeed 16`), jump distances, and camera angles BEFORE sculpting details!
2. **Stage 2 — Modular Kit Construction**: Build reusable snapped pieces (`Wall_4x12`, `TerraceEdge_8`, `FencePost`, `MarketAwning`, `BiomeGate`, `Tree_Small/Med/Large`) stored in `ServerStorage/MapKits` or `ReplicatedStorage/Assets`. Instance variants by slight scale (`0.9–1.15`), yaw rotation (`0/90/180/270`), and subtle hue shifts.
3. **Stage 3 — Biome & Storytelling Layer**:
   - **Stud / Voxel Simulator Style**: Checkered two-tone stud ground tiles, terraced cliff walls with jagged overhanging grass lips, modular voxel trees, striped market awnings, glowing rune pedestals, crisp biome gate signs (`AREA 1 FOREST`, `AREA 2 SAVANNA`).
   - **Stylized Low-Poly / Fantasy**: Sculpted organic terrain hills + smooth flat-shaded low-poly rocks, layered silhouette cliffs, stylized foliage cards, focal ruined arches.
   - **Semi-Realistic / PBR / Horror**: `Terrain` heightmaps + `MaterialVariant` overrides + `MeshPart` architecture with trim sheets, architectural decals (wear, stains, puddles, signage), grounded prop clutter (cables, crates, benches, streetlamps).
4. **Stage 4 — Optimization & Collision Hygiene**:
   - Set **`Anchored = true`** on 100% of static scenery.
   - Set **`CanCollide = false`, `CanQuery = false`, `CanTouch = false`** on ALL non-playable decorative details (leaves, grass blades, wall trim, trim molding, hanging lanterns, decals, cliff overhang studs) — massively slashes physics & raycast overhead!
   - Replace complex mesh collisions with simple invisible `Part` blocker hulls (`CollisionFidelity = Box` or `CanCollide = false` + clean invisible collider).
   - Set **`CastShadow = false`** on small foliage/trim/interior props to preserve shadow map resolution for Hero architecture.
5. **Stage 5 — `StreamingEnabled`, SLIM LOD & Map Optimization**:
   - For maps > `1,200` studs or > `12,000` parts, enable `Workspace.StreamingEnabled = true` with **`StreamOutBehavior = Enum.StreamOutBehavior.Opportunistic`**.
   - Set **`Model.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM`** on static environment models and opt into **Expanded Terrain** (up to 62 custom terrain materials + smaller place files).
   - Set `ModelStreamingMode`:
     - `Persistent` → Critical spawns, global portals, lobby landmarks scripts always reference.
     - `Atomic` → Interactive stations, vehicles, doors, shops (all children arrive together so scripts never see half-loaded stalls!).
     - `Default` → General scenery and distant props.
   - Pair with **`bloxills-objects`** for modular prop construction, **`bloxills-optimization`** for full draw-call/shadow/memory map tuning, and official Studio skill `rbx-convert-to-streaming`.

---

## 4. Anti-Patterns to Reject
- Giant flat empty baseplates with scattered disconnected shops 300 studs apart ("walking simulator boredom").
- Z-fighting coplanar parts (two parts sharing the exact same Y or X face flickering wildly).
- Building entire buildings out of hundreds of nested CSG `UnionOperation`s (ballooning triangle count and corrupted collision hulls).
- Third-person cameras slamming into low 7-stud ceilings or narrow 5-stud doors.
- Unanchored decorative models exploding across the map on spawn.
