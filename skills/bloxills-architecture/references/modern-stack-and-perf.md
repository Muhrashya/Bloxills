# Modern Roblox Tooling Stack & Performance Optimization Playbook

---

## 1. Recommended 2026 Stack Matrix

| Layer | Action / Combat / High-Entity Stack | Simulator / RPG / UI-Heavy Stack |
| :--- | :--- | :--- |
| **Sync Tool** | `Rojo` (or `Argon`) | `Rojo` (or Studio Native + MCP) |
| **Packages** | `Wally` or `Pesde` (pick ONE per repo!) | `Wally` or `Pesde` |
| **Lint & Format** | `Selene` + `StyLua` + `luau-lsp` | `Selene` + `StyLua` + `luau-lsp` |
| **Architecture** | Modular Services + `Jecs` ECS for entities | Modular Services (`Init` → `Start`) |
| **Data** | `ProfileStore` + `MemoryStoreService` | `ProfileStore` + `OrderedDataStore` |
| **Networking** | `Blink` or `ByteNet` | Typed Remote wrappers / `Replica` |
| **UI** | `Vide` or `Fusion` + Native `StyleSheet` | Studio + Native `StyleSheet` / `React-Lua` / `Vide` |
| **Admin** | `Centurion` / `Conch` / `Cmdr` | `Cmdr` + Custom Admin Dashboard UI |

---

## 2. Deterministic Bootstrapper Pattern (`main.server.luau`)

```lua
--!strict
local ServicesFolder = script.Parent.services

local ORDER = {
	"DataService",
	"PolicyServiceWrapper",
	"EconomyService",
	"InventoryService",
	"AdminService",
	"WeatherService",
}

local loaded: { any } = {}

-- Phase 1: Require & Init (synchronous wiring, zero cross-service runtime assumptions)
for _, name in ORDER do
	local mod = require(ServicesFolder[name])
	table.insert(loaded, mod)
	if mod.Init then
		mod.Init()
	end
end

-- Phase 2: Start (safe to call other services & connect PlayerAdded)
for _, mod in loaded do
	if mod.Start then
		task.spawn(mod.Start)
	end
end
```

---

## 3. High-Leverage Performance Fixes (Before Buying More Optimization Time)

1. **NPC Scaling**: Replace `Humanoid` on non-player mobs/pets/animals with:
   - Server stores simple position + velocity + target state (pure numbers/Vector3 in Luau array or `Jecs` ECS — easily handles **1,000+ entities at < 2ms/frame**!).
   - Replicate compressed positions at `10–15 Hz` via `UnreliableRemoteEvent` / `Blink` buffer.
   - Client interpolates `Model:PivotTo()` smoothly at 60 FPS and drives `AnimationController` + `Animator`!
2. **Physics & Collision Groups**:
   - Disable Player-to-Player and Pet-to-World collisions via **`workspace:RegisterCollisionGroup`** / **`workspace:CollisionGroupSetCollidable`** (WorldRoot APIs supersede legacy `PhysicsService` methods!).
   - Use **`workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)`** for batch anchored part transforms.
   - Disable `CanTouch` and `CanQuery` on all decorative scenery & VFX parts. See **`bloxills-optimization`** and **`bloxills-physics`** for full playbooks.
3. **CollectionService Over Polling**:
   - Tag interactive objects (`"UpgradeBench"`, `"ShopZone"`, `"DamageTrap"`, `"JuicyButton"`) and drive behavior via `CollectionService:GetInstanceAddedSignal(tag)` — works automatically with `Workspace.StreamingEnabled` as chunks stream in and out!
4. **Parallel Luau (`Actor`)**:
   - Only use when a single computation exceeds `~1–2 ms` (e.g., voxel generation, spatial hashing, AI flocking). Remember you CANNOT write most Roblox Instance properties while desynchronized — compute pure data after `task.desynchronize()`, call `task.synchronize()`, then apply results in batch.
