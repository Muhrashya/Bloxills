---
name: bloxills-architecture
description: >-
  Modern Roblox engineering & Luau architecture skill. Covers
  `--!strict`/`--!native`, Rojo/Argon/Studio modular service structure,
  Wally/Pesde, Jecs ECS, Blink/ByteNet buffer networking, Replica/Charm state
  sync, Parallel Luau (`Actor`), and `Trove`/`Janitor` lifecycle cleanup.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Architecture — Modern 2026 Luau, Tooling & Performance

Write Roblox codebases that scale cleanly from solo prototype to 50,000 CCU without turning into spaghetti `Script` trees scattered across `Workspace`.

---

## 1. Clean Project Structure (Rojo / Argon / Studio Standard)

Organize by **Domain Feature Modules** with a Single-Script Bootstrapper (one Server entrypoint, one Client entrypoint, deterministic `Init()` → `Start()` lifecycle — NO race conditions between 40 random `Script`s!):

```text
src/
├── server/
│   ├── main.server.luau          # Bootstraps all Services in deterministic Init -> Start order
│   └── services/                 # Authoritative modules (DataService, EconomyService, CombatService, AdminService)
├── client/
│   ├── main.client.luau          # Bootstraps all Controllers in Init -> Start order
│   └── controllers/              # InputController, UiController, VfxController, AudioController, WeatherController
└── shared/
    ├── config/                   # Immutable game balance catalogs (Items, Bows, Benches, Biomes, RarityTable)
    ├── net/                      # Blink/ByteNet schemas or typed Remote registry
    ├── types/                    # Shared Luau `--!strict` exported types
    └── util/                     # Spring, FormatNumber, Guard, Trove/Janitor
```

---

## 2. Modern 2026 Luau Standards

1. **Always start modules with `--!strict`** (use `--!native` selectively on pure math/physics/ECS hot loops after benchmarking — avoid `--!native` on heavy Roblox C-bridge Instance-property loops where it gives little benefit).
2. **Task Library Only**: `task.wait`, `task.spawn`, `task.defer`, `task.delay`, `task.cancel` — NEVER deprecated `wait`, `spawn`, `delay`.
3. **Deterministic Lifecycle Cleanup**: Every dynamic entity, character controller, UI modal, and event listener MUST bind cleanup via **`Trove`** or **`Janitor`** (`trove:Connect(...)`, `trove:Add(...)`, `trove:Destroy()`). Zero orphaned connections!
4. **Modern Engine APIs**:
   - **Spatial Queries**: `Workspace:Raycast`, `Blockcast`, `Spherecast`, `Shapecast`, `GetPartBoundsInBox`, `GetPartBoundsInRadius` (with reusable `RaycastParams` / `OverlapParams` — never allocate new Params inside `Heartbeat`!).
   - **Input**: **`InputActionSystem`** (`InputContext`, `InputAction`, `InputBinding`) to map Touch/Keyboard/Gamepad cleanly without spaghetti `UserInputService` branches.
   - **Buffers**: Use Luau `buffer` (`buffer.create`, `buffer.writef32`, `buffer.writeu16`) or **Blink / ByteNet** for high-frequency networking (combat, projectiles, 100+ NPC sync) — cuts bandwidth by **5×–10×** over string/table Remotes!

---

## 3. Picking the Right Pattern (Avoid Over-Engineering!)

| System Need | Recommended 2026 Pattern | Avoid |
| :--- | :--- | :--- |
| **Standard Game Systems** (Shops, Quests, Economy, Admin) | Lean Modular Services (`Init` / `Start` Luau tables) | Legacy monolithic Knit boilerplate |
| **High-Entity Simulations** (500+ zombies, bullets, tower defense units, complex buffs) | **`Jecs`** ECS (cache-friendly queries, clean component composition) | 500 individual `Script`s inside NPC models! |
| **State Replication (Server → Client)** | **`Replica`** or **`Charm`** / typed delta events | Firing full player save table every update |
| **Fast Action Networking** | **`Blink`** (IDL codegen to buffers) or **`ByteNet`** | Uncompressed raw RemoteEvent tables at 60 Hz |
| **CPU-Heavy Math** (Procedural terrain, pathfinding grids, boids, raycast batches) | **Parallel Luau (`Actor` + `task.desynchronize()` / `task.synchronize()`)** | Blocking main server `Heartbeat` thread |

---

## 4. Performance Targets & Profiling Discipline

Detailed optimization playbook in [references/modern-stack-and-perf.md](./references/modern-stack-and-perf.md):
- **Client Frame Time**: `< 16.6 ms` (60 FPS target; aim `< 11 ms` on mid-range desktop so budget mobile devices stay smooth).
- **Server Heartbeat**: `< 8–10 ms` per frame (keeps server physics & replication crisp at full capacity).
- **Network Recv/Send**: `< 30–50 KB/s` average per player (spikes > 100 KB/s cause mobile rubber-banding!).
- **Memory**: Flat curve over 10+ minutes of play (verify with Studio `rbx-luau-heap-profiling` + `rbx-perf-profiling` + `rbx-scene-analysis`).
- **Hot-Loop Sins to Kill Immediately**:
  - `Instance.new("Part", parent)` → ALWAYS set properties first, `.Parent` LAST.
  - `workspace:GetDescendants()` inside `Heartbeat` / `RenderStepped` → use **`CollectionService:GetTagged()`** + `GetInstanceAddedSignal`!
  - `Humanoid` on 200 dumb NPCs → use lightweight `AnimationController` + server CFrame/ECS movement (a single `Humanoid` costs huge physics & state-machine CPU!).
  - Unthrottled `.Touched` spam on every step → debounce or use spatial queries / `ZonePlus`-style bounding checks!
