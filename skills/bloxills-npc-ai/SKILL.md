---
name: bloxills-npc-ai
description: >-
  Roblox NPC, enemy AI, boss, pet follower, and crowd engineering skill. Covers
  `PathfindingService` (`CreatePath`, `ComputeAsync`, `Path.Blocked`,
  `PathfindingModifier`, `PathfindingLink`), staggered state machines/behavior
  trees, server `SetNetworkOwner(nil)`, boss telegraphs, and 500+ zero-Humanoid
  mobs.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills NPC AI — Pathfinding, Bosses, Pets & 500+ Mob Scaling

Never put a `Script` with `while true do wait() end` inside every NPC! A single poorly-architected mob spawner can bring a 50-player server to 15 FPS. Drive all NPCs from **one centralized, staggered server AI loop** and drop `Humanoid` completely when scaling past ~40–60 entities.

---

## 1. Choose the Right NPC Tier

| Entity Count & Role | Architecture Tier | Physics / Animation |
| :--- | :--- | :--- |
| **1 – 30 Complex Enemies / Bosses** (needs jumping, stairs, terrain climbing, knockback) | **Humanoid + Staggered Server AI Loop** (`5–10 Hz` think rate, `SetNetworkOwner(nil)`) | `Humanoid:MoveTo` + `PathfindingService` + `Animator` |
| **30 – 600+ Mobs / Tower Defense / Animals / Pets** | **Zero-Humanoid Data-Driven (Array / `Jecs` ECS)** — server tracks pure `{ Pos, Vel, Target, HP, State }` + replicates compressed updates at `10–15 Hz` via `UnreliableRemoteEvent` / `Blink` | Client interpolates via `workspace:BulkMoveTo` / `PivotTo` + client `AnimationController`! |
| **Static Shopkeepers / Quest NPCs** | **Anchored Client-Animated Model** (zero server physics, zero Humanoid overhead!) | Client `AnimationController` idle + `ProximityPrompt` |

---

## 2. Modern `PathfindingService` Rules

1. **Always use `PathfindingService:CreatePath(agentParams)` + `path:ComputeAsync(start, goal)`** — NEVER deprecated `FindPathAsync()`!
2. **Reuse `Path` objects per agent archetype** (`ZombiePath`, `BossPath`); NEVER call `ComputeAsync()` every frame! Recompute only when:
   - Target moved `> 6–8 studs` since last compute, OR every `0.5–1.0s`, OR `path.Blocked` fires.
3. **Line-of-Sight Shortcut**: Before computing a path, cast a fast `workspace:Raycast` (or `Spherecast` with `AgentRadius`) to the target. If unobstructed on flat ground, skip pathfinding completely and call `humanoid:MoveTo(targetPos)` directly!
4. **Shape Navigation Intentionally**:
   - **`PathfindingModifier`**: Child of a region/part with `Label = "Lava"` (matched in `Costs = { Lava = math.huge }`, `{ Water = 20 }`) or `PassThrough = true` on breakable doors/gates.
   - **`PathfindingLink`**: Connects two `Attachment`s across gaps, ladders, jump pads, or teleporters (`waypoint.Action == Enum.PathWaypointAction.Custom`, check `waypoint.Label`).
5. **Limits & Stuck Recovery**:
   - Straight-line limit `<= 3,000` studs (use intermediate patrol nodes for cross-map travel); always compute paths **server-side** (client navmesh misses streamed-out chunks!).
   - Track progress every `1.5s`; if NPC moved `< 1.5` studs while chasing, trigger jump / sidestep / recompute / leash return so enemies NEVER get permanently wedged on corners.

---

## 3. Perception, State Machines & Boss Telegraphing

Full state-machine + zero-Humanoid pet/crowd interpolation blueprints in [references/ai-patterns-and-scaling.md](./references/ai-patterns-and-scaling.md):
- **Stagger Thinking**: `if (i + frame) % 6 == 0 then think(npc) end` spreads AI CPU smoothly across frames (zero periodic spikes!).
- **Fair Perception**: Combine squared distance check (`distSq <= aggroSq` avoids `math.sqrt`!), FOV cone (`lookVector:Dot(dir) > 0.35`), LOS raycast, and `0.25–0.4s` reaction delay so enemies feel natural rather than omniscient aimbots.
- **Readable Boss Design**: Every heavy boss attack runs `Telegraph (0.6–1.2s glowing ground AoE + audio cue + windup anim)` → `Active Hitbox (server Shapecast/Overlap)` → `Recovery Window (punishable!)`.
- **Pet / Animal Followers (Simulators)**: Never let pets collide with players or terrain (`CanCollide = false`, `CollisionGroup = "Pets"`), never run pet `Humanoid`s on the server — store equipped pet IDs in player attributes and let every client render smooth spring-bobbing followers in a semicircular formation behind the character!
