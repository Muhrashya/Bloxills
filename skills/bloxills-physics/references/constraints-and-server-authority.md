# Physics Recipes: Projectiles, Impact Summaries & Server Authority

---

## 1. Lag-Free Stepped Projectile Pattern (Client Visual + Server Authoritative Sweep)

Never spawn unanchored physics parts for fast arrows/bullets (they tunnel through thin walls and lag servers!). Step projectiles mathematically using `Spherecast` / `Raycast`:

```lua
--!strict
local RunService = game:GetService("RunService")

export type ProjectileConfig = {
	Origin: Vector3,
	Velocity: Vector3,
	Gravity: Vector3,
	Radius: number,
	MaxLifetime: number,
	Exclude: { Instance },
	OnStep: ((pos: Vector3, vel: Vector3) -> ())?,
	OnHit: (result: RaycastResult) -> (),
}

local function launchProjectile(cfg: ProjectileConfig): () -> ()
	local pos = cfg.Origin
	local vel = cfg.Velocity
	local elapsed = 0

	local params = RaycastParams.new()
	params.ExcludeInstances = cfg.Exclude
	params.IgnoreWater = true
	params.RespectCanCollide = true

	local conn: RBXScriptConnection
	conn = RunService.PostSimulation:Connect(function(dt: number)
		elapsed += dt
		if elapsed >= cfg.MaxLifetime then
			conn:Disconnect()
			return
		end

		local nextVel = vel + cfg.Gravity * dt
		local delta = (vel + nextVel) * (0.5 * dt) -- Verlet midpoint accuracy!
		local hit = if cfg.Radius > 0
			then workspace:Spherecast(pos, cfg.Radius, delta, params)
			else workspace:Raycast(pos, delta, params)

		if hit then
			conn:Disconnect()
			cfg.OnHit(hit)
			return
		end

		pos += delta
		vel = nextVel
		if cfg.OnStep then
			cfg.OnStep(pos, vel)
		end
	end)

	return function()
		if conn.Connected then conn:Disconnect() end
	end
end

return launchProjectile
```

---

## 2. Impact Speed Detection with `BindToCollisionSummaries` (`--!strict`)

```lua
--!strict
local function bindHardImpact(part: BasePart, minSpeed: number, onImpact: (point: Vector3, speed: number, other: BasePart) -> ()): RBXScriptConnection
	return part:BindToCollisionSummaries(function(summaries: { any })
		for _, s in summaries do
			local headOn = math.abs(s.RelativeVelocity:Dot(s.Normal))
			if headOn >= minSpeed then
				onImpact(s.Point, headOn, s.Part1)
			end
		end
	end)
end
```

---

## 3. Server Authority (`Workspace.AuthorityMode = Server`) Checklist
1. Enable in Workspace (`AuthorityMode = Server` auto-enables `NextGenerationReplication`, `PlayerScriptsUseInputActionSystem`, `SignalBehavior = Deferred`, `UseFixedSimulation`, `StreamingEnabled`).
2. Put shared movement/dash/combat simulation inside `ReplicatedStorage/Shared/SimMovement.luau`, required by **both** Server and Client, bound via `RunService:BindToSimulation(stepFn)`.
3. NEVER read `UserInputService` inside `BindToSimulation` — read `InputAction:GetState()` from `InputContext` parented under `Player`!
4. Play gameplay animations from shared simulation code so reconciliation doesn't undo client-only `track:Play()`.
5. Use `player:GetCameraState()` server-side whenever you need player aim direction (`CFrame.LookVector`), `FieldOfView`, or `ViewportSize`.
