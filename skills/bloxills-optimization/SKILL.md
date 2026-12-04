---
name: bloxills-optimization
description: >-
  Roblox map, rendering, memory/OOM, network, and Luau performance skill. Covers
  `SLIM` LOD, `StreamingEnabled`, draw-call/shadow/collision pruning, 500-stud
  budgets, MicroProfiler, Luau Heap, `ServerLowMemoryWarning`, `BulkMoveTo`,
  `--!native`, and Parallel Luau.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills Optimization — Map, Rendering, Memory, Network & CPU Mastery

**Always measure before optimizing.** Identify whether the bottleneck is **Map/GPU rendering**, **Client RAM/OOM**, **Server CPU/Physics**, or **Network Replication**, then execute surgical high-leverage fixes.

---

## 1. Performance Targets (Mobile-First 2026 Standards)

| Budget Category | Target | Critical Ceiling | Primary Tool |
| :--- | :--- | :--- | :--- |
| **Client Frame Time** | `< 11 ms` desktop / `< 16.6 ms` mobile (60 FPS) | `> 20 ms` | MicroProfiler (`Ctrl+Alt+F6`) |
| **Server Heartbeat** | `>= 58 Hz` (`< 10 ms/step`) | `< 45 Hz` | Dev Console (`F9`) → Server Stats |
| **Client Memory (Mobile OOM)** | `< 800 MB` | `> 1.2 GB` (low-end Android crashes!) | Dev Console → Memory / `SceneAnalysisService` |
| **Server Memory** | Flat over hours; hook `game.ServerLowMemoryWarning` | Rising slope = leak | Luau Heap Snapshots + Scene Analysis |
| **Network Recv/Send** | `< 35 KB/s` avg per player | `> 80 KB/s` spikes | Dev Console → Network / Network Simulator |
| **Draw Calls / Triangles** | `< 450` draw calls, `< 350k` tris in view | `> 900` draw calls | Render Stats (`Shift+Ctrl+F2`) |

---

## 2. Map Optimization Playbook (Turning Laggy Maps into 60 FPS)

Full diagnostic & automated Studio optimization script in [references/map-and-runtime-optimization.md](./references/map-and-runtime-optimization.md). Run these **8 high-ROI map passes**:

1. **Strip Unused Physics & Raycast Flags on Scenery**:
   - Every pure-visual part (foliage, wall trim, studs, rocks, signs, distant mountains, props behind colliders): set **`CanCollide = false`, `CanQuery = false`, `CanTouch = false`**, and **`CastShadow = false`** on small parts (`Size.Magnitude < 6`).
   - Anchor 100% of static map geometry (`Anchored = true`).
2. **Optimize `MeshPart` Instancing & Fidelity**:
   - **Shared `MeshId` = hardware instanced (super cheap!)**; 200 slightly different CSG `UnionOperation`s = 200 draw calls + huge triangle bloat! Replace repeated unions with ONE `MeshPart` instanced cleanly.
   - Set **`RenderFidelity = Enum.RenderFidelity.Automatic` or `Performance`** on environment meshes.
   - Set **`CollisionFidelity = Box` or `Hull`** (or `Tunable` with reduced `CollisionPrecision` in Studio) on props — NEVER leave `PreciseConvexDecomposition` on decorative trees, fences, or furniture!
3. **Enable `Model.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM`** on static map building/environment `Model`s so Roblox generates ultra-lean far-distance SLIM LODs automatically!
4. **Configure `Workspace.StreamingEnabled` Properly**:
   - Enable on all medium/large maps (`> 1,000` studs or `> 12,000` parts).
   - Set `StreamingMinRadius` (e.g., `64–128`), `StreamingTargetRadius` (e.g., `256–512`), **`StreamOutBehavior = Enum.StreamOutBehavior.Opportunistic`** (frees mobile RAM automatically!).
   - Group related props into medium-sized `Model`s (NOT one giant 10,000-part `Map` model that can never stream partially!). Tag critical lobbies `Persistent` and interactive stations `Atomic`.
5. **Budget the 500-Stud Low-Quality Draw Floor**:
   - Roblox Graphics Quality Level 1 now renders at least **500 studs** (up from 200). Always test maps at **Studio Settings → Rendering → Editor Quality Level 1** and pair `Atmosphere.Density` + SLIM LOD so distant zones don't overwhelm mobile GPUs.
6. **Prune Shadow-Casting Lights & Overdraw**:
   - Keep active **`Shadows = true`** `PointLight`/`SpotLight`/`SurfaceLight` count **`<= 6–10`** in any camera view. Disable `Shadows` on ambient fill lights and lamps!
   - Eliminate stacked semi-transparent `Glass`/water/smoke planes and huge full-screen `ParticleEmitter`s (transparent overdraw kills mobile fill-rate!).
7. **Consolidate Parts & Optimize Terrain**:
   - Merge flat tiled floor/wall grids into single large parts with tiled `MaterialVariant` / `Texture` instead of 1,000 tiny floor blocks.
   - Use **Expanded Terrain** (`Workspace` → Expanded Terrain) for smaller place files and faster streaming; keep terrain shells thick enough to prevent LOD holes, and prune unused underground voxels.
8. **Texture Memory Hygiene**:
   - Deduplicate identical textures, cap non-hero textures at `512×512`, use trim sheets & shared color-palette atlases (`256×256`), avoid `SurfaceAppearance` on tiny distant pebbles.

---

## 3. Runtime CPU, Physics, Memory & Network Optimization

1. **Instrument First**:
   - Label memory & CPU threads with `debug.setmemorycategory("SystemName")` and `debug.profilebegin("Name")` / `debug.profileend()`.
2. **Handle Server Low Memory Gracefully**:
   - Connect **`game.ServerLowMemoryWarning`** on the server to immediately purge temporary debris, pause ambient mob spawners, and log alerts before an OOM crash!
3. **Batch Bulk Transforms**:
   - Use **`workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)`** (or `Enum.BulkMoveMode.NoEvents` for pure visual motion!) when moving dozens/hundreds of anchored parts/projectiles per frame.
4. **Adaptive Physics & Zero-Humanoid Crowds**:
   - Set `Workspace.PhysicsSteppingMethod = Enum.PhysicsSteppingMethod.Adaptive` unless building deterministic precision machinery.
   - Replace `Humanoid` on crowds/pets/TD enemies with pure Luau/ECS state + client `BulkMoveTo`/`PivotTo` interpolation!
5. **Hot-Loop Luau & Parallel Actors**:
   - Cache services, `RaycastParams`, `OverlapParams`, and `CollectionService:GetTagged()` sets outside frame loops. Reuse tables via `table.clear()`.
   - Use `@native` (per function) or `--!native` selectively on pure math/noise/grid hot paths (never blanket-enable — native code has a global memory budget!).
   - Offload heavy raycast batches / voxel generation / AI math to **`Actor`** workers (`RunService.Heartbeat:ConnectParallel` → `task.synchronize()`), communicating via `SharedTable` or `Actor:SendMessage`.
6. **Network Bandwidth Discipline**:
   - Never replicate cosmetic tweens/particles/day-night `ClockTime` from Server! Compute smooth visuals client-side from `workspace:GetServerTimeNow()`.
   - Batch frequent updates at `10–20 Hz` using `UnreliableRemoteEvent` or `Blink`/`ByteNet` buffers, and delta-compress player state.
