# Map Optimization Audit Script & Runtime Profiling Playbook

---

## 1. Safe Studio Map Optimization Pass (Run via Studio Command Bar / MCP `execute_luau`)

Inspects a target map folder (`workspace.Map`) and reports heavy bottlenecks (unanchored parts, `PreciseConvexDecomposition` meshes, excessive shadow lights, high-part-count models, CSG unions) and optionally applies non-destructive flag hygiene:

```lua
--!strict
-- Run in Roblox Studio (Edit mode) to audit & optimize a Map container.
local function auditMap(mapRoot: Instance, applySafeFixes: boolean)
	local stats = {
		TotalParts = 0,
		Unanchored = 0,
		MeshParts = 0,
		PreciseCollisions = 0,
		Unions = 0,
		ShadowLights = 0,
		ServerParticles = 0,
		TinyShadowCasters = 0,
		ModelsWithoutSlim = 0,
		FixedCount = 0,
	}

	for _, inst in mapRoot:GetDescendants() do
		if inst:IsA("BasePart") then
			stats.TotalParts += 1
			if not inst.Anchored then
				stats.Unanchored += 1
			end
			if inst:IsA("PartOperation") then
				stats.Unions += 1
			elseif inst:IsA("MeshPart") then
				stats.MeshParts += 1
				if inst.CollisionFidelity == Enum.CollisionFidelity.PreciseConvexDecomposition then
					stats.PreciseCollisions += 1
				end
				if applySafeFixes and not inst.CanCollide then
					inst.CollisionFidelity = Enum.CollisionFidelity.Box
					inst.RenderFidelity = Enum.RenderFidelity.Automatic
					inst.CanQuery = false
					inst.CanTouch = false
					stats.FixedCount += 1
				end
			end

			-- Tiny decorative parts shouldn't burn shadow map or touch/query CPU
			if inst.CastShadow and inst.Size.Magnitude < 4.5 and not inst.CanCollide then
				stats.TinyShadowCasters += 1
				if applySafeFixes then
					inst.CastShadow = false
					inst.CanQuery = false
					inst.CanTouch = false
					stats.FixedCount += 1
				end
			end
		elseif inst:IsA("Light") and inst.Shadows then
			stats.ShadowLights += 1
		elseif inst:IsA("ParticleEmitter") then
			stats.ServerParticles += 1
		elseif inst:IsA("Model") and not inst:FindFirstChildOfClass("Humanoid") then
			if inst.LevelOfDetail ~= Enum.ModelLevelOfDetail.SLIM then
				stats.ModelsWithoutSlim += 1
			end
		end
	end

	print("=== Bloxills Map Optimization Report ===")
	for k, v in stats do
		print(`  {k}: {v}`)
	end
	return stats
end

return auditMap
```

---

## 2. Diagnostic Triage Matrix (Symptom → Exact Tool → Fix)

| Symptom | First Tool to Open | Root Cause & Fix |
| :--- | :--- | :--- |
| **Client FPS drops in specific map areas** | Render Stats (`Shift+Ctrl+F2`) + MicroProfiler (`Ctrl+Alt+F6`) | High `DrawCalls` (> 500) → instance shared `MeshId`s, merge floor grids, enable `SLIM` LOD. High GPU Shadow time → disable `Shadows` on non-hero lights & tiny foliage. High overdraw → shrink transparent decals/particles. |
| **Mobile devices crash after 5–15 min** | Dev Console (`F9`) → Memory + `SceneAnalysisService` | Check `GraphicsTexture` (downsize 1024px prop textures to 512px/256px), `PlaceMemory` (enable `StreamingEnabled` + `StreamOutBehavior = Opportunistic`), `LuaHeap` (take 2 heap snapshots 3 min apart & diff retained tables/closures!). |
| **Server Heartbeat dips < 50 Hz with full lobby** | Dev Console → Script Activity + Server MicroProfiler | Replace per-entity `while true` loops with ONE staggered scheduler, anchor unanchored debris, set `SetNetworkOwner(nil)` selectively, move non-player mobs off `Humanoid` to pure Luau/ECS. |
| **Periodic stutter spikes every N seconds** | MicroProfiler spike frame dump | Synchronized autosaves, GC bursts from per-frame table allocations, or cloning huge maps at once → stagger timers with `math.random()`, object-pool VFX/mobs, chunk-spawn over frames (`task.wait()` every N items). |
| **Rubber-banding & high ping** | Network Simulator (3G/4G profile) + Network Stats | Stop server tweening/particles; batch frequent updates at `10–15 Hz` via `UnreliableRemoteEvent` or `Blink`/`ByteNet`; compress CFrames (`Vector3` + quantized yaw). |
| **Slow join / grey loading screen** | `SceneAnalysisService` + Asset preload audit | Enable `StreamingEnabled` + SLIM LOD; only `ContentProvider:PreloadAsync` essential lobby UI icons (never preload the entire map before spawning!). |

---

## 3. Server Low-Memory Emergency Guard (`--!strict`)

```lua
--!strict
local CollectionService = game:GetService("CollectionService")

game.ServerLowMemoryWarning:Connect(function()
	warn("[Optimization] ServerLowMemoryWarning fired — purging temporary debris and pausing non-essential spawners.")
	for _, debris in CollectionService:GetTagged("TempDebris") do
		debris:Destroy()
	end
	-- Signal your spawner / cache services to shed optional cached pools here
end)
```
