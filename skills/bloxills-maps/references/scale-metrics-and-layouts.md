# Map Scale Metrics & Genre Layout Blueprints

---

## 1. Genre Layout Blueprints

### A. Simulator / Tycoon Hub + Progression Corridor
- **Hub Plaza (`140 × 140` studs)**: Player spawns facing the primary progression corridor. Left/Right wings hold:
  - Upgrade / Gear Shop (`BOW SHOP`, `WEAPON SHOP`)
  - Sell / Rebirth Booth (`SELL` red/white striped awning)
  - Event / Rare Egg Pedestal (glowing focal aura + countdown billboard)
  - Training / Collector Pens (fenced interactive plots with glowing trigger rings)
  - Social Wall: Global Leaderboards (`Top Money`, `Top Power`), `UPDATE + NEW MAP IN Xd Xh Xm` timer board, `INVITE FRIEND` NPC stand.
- **Biome Corridor (`60–80` studs wide, `250–350` studs per biome)**: Straight or gently curving canyon framed by terraced voxel/cliff walls so the player ALWAYS sees the next biome gate (`AREA 2 SAVANNA`, `AREA 3 DESERT`, ...) beckoning in the distance.

### B. Competitive FPS / Arena Map (3-Lane Symmetry)
- **3 Distinct Lanes**: Left (close-quarters interiors, 15–35 stud sightlines), Mid (contested high-risk power lane, 80–140 stud sightlines with cover breaks every 25–35 studs), Right (flank/verticality lane).
- **Cover Ratios**: Waist-high crouch cover = `3.2–3.6` studs; Full standing cover = `6.5–7.5` studs; Head-glitch prevention via beveled top caps.
- **Color Coding**: Distinct warm vs cool architectural accents for Team A vs Team B bases so players orient instantly on respawn.

### C. Battlegrounds / Anime Arena
- **Open Central Fighting Bowl (`220–320` studs diameter)**: Clear, flat, distraction-free floor for reliable knockback physics + destructible outer props (trees, lampposts, crates, boulders that respawn after 20–30s!).
- **Vertical Perimeter**: Elevated walls, rooftops, and cliff plateaus (`25–45` studs high) for wall-combos and dramatic spawns without trapping players out-of-bounds.

### D. Horror / Story Map
- **Tension Pacing Loop**: Alternate **Safe Hub / Prep** (warm dim lighting, clear exits) → **Tight Corridor / Choke** (`9–12` studs wide, blind corners, audio occlusion) → **Open Danger Room** (multiple loop paths around central obstacles so players can juke/kite entities without dead-end unfairness).
- **Lighting Breadcrumbs**: Subtle practical lights (flickering exit sign, glowing fusebox, moonlit window) always guide players along the critical path in near-darkness.

### E. Open-World RPG / Exploration
- **Hub-and-Spoke Regions**: Central safe town (`250` studs) with radiating roads leading to 4–6 distinct visual biomes, each anchored by a towering silhouette landmark visible from 800+ studs (`StreamingEnabled` + `StreamingIntegrityMode = PauseOutsideLoadedArea`).
- **Point-of-Interest Cadence**: Place a visual landmark, NPC, chest, resource node, or enemy camp every **`120–180` studs** (~8–11 seconds of sprinting) so traversal never feels empty.

---

## 2. World Performance Budgets (Per Active Loaded View)

| Metric | Mobile-Safe Target | High-End Ceiling |
| :--- | :---: | :---: |
| **Rendered Triangles** | `< 350k` tris | `< 750k` tris |
| **Draw Calls** | `< 450` | `< 900` |
| **Dynamic Point/Spot Lights** | `<= 12` active in view | `<= 32` active in view |
| **Unique 1024px PBR Texture Sets** | `<= 25` loaded simultaneously | `<= 60` |
| **Part Count in Unstreamed Place** | `< 15,000` | Enable `StreamingEnabled` above 15k |
