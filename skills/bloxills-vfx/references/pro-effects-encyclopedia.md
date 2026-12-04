# Pro Roblox Effects Encyclopedia — Smears, Afterimages, Refraction, Craters & Elements

All recipes below run **100% client-side** (`--!strict`) and assume custom VFX textures were authored/loaded FIRST (`bloxills-textures`).

---

## 1. 3D Crescent Smear Arc & Multi-Ribbon Weapon Trail (`--!strict`)

```lua
--!strict
local TweenService = game:GetService("TweenService")

-- A. Spawns a dual-layer sweeping smear arc (bright core + colored/dark outer smear)
local function spawnSmearArc(
	templateMesh: MeshPart,
	originCFrame: CFrame,
	swingTiltRad: number,
	coreColor: Color3,
	outerColor: Color3,
	duration: number?
)
	local dur = duration or 0.14
	local startCf = originCFrame * CFrame.Angles(0, math.rad(75), swingTiltRad)
	local endCf = originCFrame * CFrame.Angles(0, math.rad(-95), swingTiltRad)

	local function spawnLayer(color: Color3, scaleStart: Vector3, scaleEnd: Vector3, startTrans: number, mat: Enum.Material)
		local arc = templateMesh:Clone()
		arc.Anchored = true
		arc.CanCollide = false
		arc.CanQuery = false
		arc.CanTouch = false
		arc.CastShadow = false
		arc.Material = mat
		arc.Color = color
		arc.Size = scaleStart
		arc.Transparency = startTrans
		arc.CFrame = startCf
		arc.Parent = workspace:FindFirstChild("ClientVFX") or workspace

		TweenService:Create(arc, TweenInfo.new(dur, Enum.EasingStyle.Exponential, Enum.EasingDirection.Out), {
			CFrame = endCf,
			Size = scaleEnd,
		}):Play()
		TweenService:Create(arc, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			Transparency = 1,
		}):Play()

		task.delay(dur + 0.05, function()
			if arc.Parent then arc:Destroy() end
		end)
	end

	-- Bright inner leading edge + wider saturated/ink outer smear
	spawnLayer(coreColor, Vector3.new(6, 0.35, 6), Vector3.new(11, 0.25, 11), 0.1, Enum.Material.Neon)
	spawnLayer(outerColor, Vector3.new(7, 0.55, 7), Vector3.new(13, 0.4, 13), 0.25, Enum.Material.ForceField)
end

-- B. Attaches crisp multi-ribbon brushstroke smear trails to any blade/weapon
local function attachWeaponSmearTrails(blade: BasePart, brushTexture: string, coreColor: Color3, outerColor: Color3): { Trail }
	local tip = Instance.new("Attachment")
	tip.Name = "SmearTip"
	tip.Position = Vector3.new(0, blade.Size.Y * 0.5, 0)
	tip.Parent = blade

	local mid = Instance.new("Attachment")
	mid.Name = "SmearMid"
	mid.Position = Vector3.new(0, 0, 0)
	mid.Parent = blade

	local base = Instance.new("Attachment")
	base.Name = "SmearBase"
	base.Position = Vector3.new(0, -blade.Size.Y * 0.45, 0)
	base.Parent = blade

	local function makeTrail(name: string, a0: Attachment, a1: Attachment, color: Color3, emission: number, life: number): Trail
		local t = Instance.new("Trail")
		t.Name = name
		t.Attachment0 = a0
		t.Attachment1 = a1
		t.FaceCamera = false
		t.Lifetime = life
		t.MinLength = 0.05
		t.LightEmission = emission
		t.Color = ColorSequence.new(color)
		t.Texture = brushTexture
		t.TextureMode = Enum.TextureMode.Stretch
		t.WidthScale = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.4, 0.85),
			NumberSequenceKeypoint.new(1, 0),
		})
		t.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.1),
			NumberSequenceKeypoint.new(0.6, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		})
		t.Enabled = false
		t.Parent = blade
		return t
	end

	return {
		makeTrail("CoreSmear", tip, mid, coreColor, 1.0, 0.10),
		makeTrail("OuterSmear", tip, base, outerColor, 0.2, 0.15),
	}
end

return { SpawnSmearArc = spawnSmearArc, AttachWeaponSmearTrails = attachWeaponSmearTrails }
```

---

## 2. Afterimage / Flash-Step Ghosting (`--!strict`)

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function spawnAfterimage(character: Model, tint: Color3, duration: number?)
	local dur = duration or 0.32
	local ghost = Instance.new("Model")
	ghost.Name = "Afterimage"

	for _, inst in character:GetChildren() do
		if inst:IsA("BasePart") and inst.Name ~= "HumanoidRootPart" and inst.Transparency < 1 then
			local clone = Instance.new("Part")
			clone.Size = inst.Size
			clone.CFrame = inst.CFrame
			clone.Anchored = true
			clone.CanCollide = false
			clone.CanQuery = false
			clone.CanTouch = false
			clone.CastShadow = false
			clone.Material = Enum.Material.Neon
			clone.Color = tint
			clone.Transparency = 0.45
			clone.Parent = ghost

			TweenService:Create(clone, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Transparency = 1,
			}):Play()
		end
	end

	ghost.Parent = workspace:FindFirstChild("ClientVFX") or workspace
	task.delay(dur + 0.05, function()
		if ghost.Parent then ghost:Destroy() end
	end)
end

return spawnAfterimage
```

---

## 3. Glass-Refraction Sonic Shockwave / Heat Distortion (`--!strict`)

Roblox's `Enum.Material.Glass` at `Transparency = 0.92–0.96` produces true **real-time screen-space refraction distortion** for punches, sonic booms, black holes, and explosions!

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function spawnRefractionWave(position: Vector3, startRadius: number, endRadius: number, duration: number?)
	local dur = duration or 0.28
	local sphere = Instance.new("Part")
	sphere.Name = "RefractionWave"
	sphere.Shape = Enum.PartType.Ball
	sphere.Material = Enum.Material.Glass
	sphere.Transparency = 0.93
	sphere.Color = Color3.fromRGB(220, 235, 255)
	sphere.Anchored = true
	sphere.CanCollide = false
	sphere.CanQuery = false
	sphere.CanTouch = false
	sphere.CastShadow = false
	sphere.Size = Vector3.one * (startRadius * 2)
	sphere.CFrame = CFrame.new(position)
	sphere.Parent = workspace:FindFirstChild("ClientVFX") or workspace

	TweenService:Create(sphere, TweenInfo.new(dur, Enum.EasingStyle.Exponential, Enum.EasingDirection.Out), {
		Size = Vector3.one * (endRadius * 2),
		Transparency = 1,
	}):Play()

	task.delay(dur + 0.05, function()
		if sphere.Parent then sphere:Destroy() end
	end)
end

return spawnRefractionWave
```

---

## 4. Raycast Material-Matched Ground Crater & Debris (`--!strict`)

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function spawnCrater(origin: Vector3, radius: number, segments: number?, ignoreList: { Instance }?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignoreList or {}
	local hit = workspace:Raycast(origin + Vector3.new(0, 4, 0), Vector3.new(0, -16, 0), params)
	if not hit then return end

	local count = segments or 12
	local groundMat = hit.Instance.Material
	local groundCol = hit.Instance.Color
	local container = Instance.new("Folder")
	container.Name = "CraterVFX"
	container.Parent = workspace:FindFirstChild("ClientVFX") or workspace

	for i = 1, count do
		local angle = (i / count) * math.pi * 2 + (math.random() - 0.5) * 0.25
		local offset = Vector3.new(math.cos(angle) * radius, -0.35, math.sin(angle) * radius)
		local rock = Instance.new("Part")
		rock.Anchored = true
		rock.CanCollide = false
		rock.CanQuery = false
		rock.CanTouch = false
		rock.Material = groundMat
		rock.Color = groundCol
		rock.Size = Vector3.new(radius * 0.48, radius * 0.26, radius * 0.42) * (0.8 + math.random() * 0.45)

		local pos = hit.Position + offset
		local targetCf = CFrame.lookAt(pos, hit.Position) * CFrame.Angles(math.rad(-28 - math.random() * 18), 0, math.rad((math.random() - 0.5) * 16))
		rock.CFrame = targetCf * CFrame.new(0, -1.5, 0)
		rock.Parent = container

		-- Pop up fast on impact, hold 3.2s, sink smoothly into ground
		TweenService:Create(rock, TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
			CFrame = targetCf,
		}):Play()
		task.delay(3.2 + math.random() * 0.6, function()
			if rock.Parent then
				TweenService:Create(rock, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
					CFrame = targetCf * CFrame.new(0, -2.2, 0),
					Transparency = 1,
				}):Play()
			end
		end)
	end

	task.delay(4.8, function()
		if container.Parent then container:Destroy() end
	end)
end

return spawnCrater
```

---

## 5. Procedural Jagged Lightning Arc (`Beam` Chain)

To build realistic branching electricity in pure Roblox Studio:
1. Create `N = 6..10` `Attachment` points interpolated from `startPos` to `endPos`.
2. Displace interior points perpendicular to the arc direction by `jitter = dist * 0.12 * math.sin(t * math.pi)` (tapers to zero at endpoints so bolt stays pinned to source & target!).
3. Link consecutive points with a narrow additive `Beam` (`Width = 0.35–0.75`, `LightEmission = 1`, crisp white-cyan core) + wider faint halo `Beam` (`Width = 1.6`, `Transparency = 0.65`).
4. Re-jitter interior `Attachment.WorldPosition` every **`0.035s`** (~28 Hz) for `0.2–0.4s` alongside velocity-parallel spark bursts and a brief flickering `PointLight`!

---

## 6. Elemental Visual Signature Recipes

| Element | Core Layer (`LightEmission = 1`) | Contrast / Silhouette Layer (`LightEmission = 0`) | Signature Motion & Texture |
| :--- | :--- | :--- | :--- |
| **Fire / Magma** | Bright yellow-white (`#FFF2B0 → #FF6A1A`) | Dark crimson/charcoal rolling smoke (`#1D1418`) | 4×4 fire tongue flipbook + upward `Acceleration (0, +16, 0)` + rising embers |
| **Lightning / Thunder** | White-cyan (`#FFFFFF → #4CE8FF`) | Deep electric blue glow (`#1442FF`) | Midpoint-displaced `Beam` arcs + sharp `VelocityParallel` zapping sparks |
| **Ice / Frost** | Pale cyan-white crystal glint (`#E8FBFF → #5ED6FF`) | Translucent faceted ice shards (`Glass` + `SurfaceAppearance`) | Sharp triangular prism chunks + downward heavy cold mist (`Acceleration (0, -6, 0)`) |
| **Water / Ocean** | Crisp white foam spray (`#FFFFFF`) | Deep teal/azure liquid ribbon (`#1278C4`, glossy specular) | Splashing flipbook + droplets with gravity `-32` + expanding surface ripple rings |
| **Wind / Air Cuts** | Thin white-mint slicing arcs (`#E8FFF8`) | Faint dust/leaf scatter matching terrain | High-speed curved crescent smears + spiraling ribbon `Beam`s |
| **Void / Cursed Energy** | Saturated violet/magenta rim (`#C43BFF` or `#FF2A55`) | **Pure jet-black core (`#09060D`, `LightEmission = 0`)** | Slow heavy upward wisps + `Glass` distortion sphere + inverted impact frames |
| **Holy / Celestial** | Blazing warm gold-white (`#FFF7CC → #FFD046`) | Subtle pale amber halo | Vertical light pillars + 4-point twinkling stars + rotating geometric rune rings |
