# Roblox VFX Technical Recipes & Pooling Utility

---

## 1. Burst VFX Trigger Helper (`--!strict`)

Supports studio-authored VFX templates with numeric `EmitCount` and `EmitDelay` attributes on every `ParticleEmitter` (the Roblox VFX community standard used by VFX plugins & artists!):

```lua
--!strict
local TweenService = game:GetService("TweenService")

local function getQualityMultiplier(reducedVfx: boolean): number
	if reducedVfx then
		return 0.35
	end
	local level = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	if level == 0 then return 0.75 end -- Automatic
	if level <= 3 then return 0.40 end
	if level <= 6 then return 0.75 end
	return 1.0
end

local function emitVfxTemplate(template: Instance, targetCFrame: CFrame, reducedVfx: boolean?, scale: number?): ()
	local mult = getQualityMultiplier(reducedVfx == true)
	local s = scale or 1
	local clone = template:Clone()

	if clone:IsA("BasePart") then
		clone.CFrame = targetCFrame
		clone.Anchored = true
		clone.CanCollide = false
		clone.CanQuery = false
		clone.CanTouch = false
		clone.CastShadow = false
	elseif clone:IsA("Model") then
		clone:PivotTo(targetCFrame)
		if s ~= 1 then clone:ScaleTo(s) end
	end

	clone.Parent = workspace:FindFirstChild("ClientVFX") or workspace

	local maxLife = 0.5
	for _, desc in clone:GetDescendants() do
		if desc:IsA("ParticleEmitter") then
			local count = (desc:GetAttribute("EmitCount") :: number?) or 12
			local delaySec = (desc:GetAttribute("EmitDelay") :: number?) or 0
			local emitAmount = math.max(1, math.round(count * mult))
			maxLife = math.max(maxLife, delaySec + desc.Lifetime.Max + 0.15)
			if delaySec > 0 then
				task.delay(delaySec, function()
					if desc.Parent then desc:Emit(emitAmount) end
				end)
			else
				desc:Emit(emitAmount)
			end
		elseif desc:IsA("PointLight") then
			local startBright = desc.Brightness
			local dur = (desc:GetAttribute("FadeDuration") :: number?) or 0.25
			maxLife = math.max(maxLife, dur + 0.1)
			TweenService:Create(desc, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Brightness = 0,
			}):Play()
		end
	end

	task.delay(maxLife, function()
		if clone.Parent then
			clone:Destroy()
		end
	end)
end

return emitVfxTemplate
```

---

## 2. Exact `ParticleEmitter` Recipe Presets

### A. Crisp Impact Sparks (Melee / Hit / Upgrade)
- `Texture`: elongated soft spark streak
- `Orientation`: `Enum.ParticleOrientation.VelocityParallel`
- `LightEmission`: `1` | `Brightness`: `2.5`
- `Lifetime`: `NumberRange.new(0.18, 0.38)`
- `Speed`: `NumberRange.new(28, 55)` | `Drag`: `7` | `Acceleration`: `Vector3.new(0, -30, 0)`
- `Size`: `NumberSequence` `0.45 → 0.15 → 0` | `Squash`: `NumberSequence` `1.2 → 0.2`
- `SpreadAngle`: `Vector2.new(180, 180)`

### B. 4-Point Star Reveal / Level-Up Twinkle
- `Texture`: crisp 4-point sparkle star with soft alpha halo
- `LightEmission`: `1` | `Brightness`: `2.0`
- `Lifetime`: `NumberRange.new(0.45, 0.9)`
- `Speed`: `NumberRange.new(4, 14)` | `Drag`: `3.5`
- `Size`: `NumberSequence` `0 → 1.4 (at 0.2) → 0`
- `RotSpeed`: `NumberRange.new(-45, 45)`

### C. Celebration Confetti Burst
- `Texture`: crisp tilted rectangle sprite (white texture tinted via `ColorSequence`)
- `LightEmission`: `0.15` (keeps saturated colors readable in daylight!)
- `Color`: Multi-stop vibrant `ColorSequence` (gold, cyan, magenta, lime)
- `Lifetime`: `NumberRange.new(0.9, 1.5)`
- `Speed`: `NumberRange.new(18, 34)` | `Drag`: `3.2` | `Acceleration`: `Vector3.new(0, -24, 0)`
- `SpreadAngle`: `Vector2.new(65, 65)` | `RotSpeed`: `NumberRange.new(-360, 360)`

### D. Shockwave Ground Ring
- `Texture`: radial glowing ring
- `Orientation`: `Enum.ParticleOrientation.VelocityPerpendicular` (or flat `MeshPart` ring tweened!)
- `LightEmission`: `0.9` | `Speed`: `NumberRange.new(0.01, 0.01)` (keeps emitter aligned without moving)
- `Size`: `NumberSequence` `0.5 → 14` (fast expansion curve)
- `Transparency`: `NumberSequence` `0 → 0.15 (at 0.35) → 1`
- `Lifetime`: `NumberRange.new(0.28, 0.35)`

---

## 3. Anime Impact Frame Utility (`--!strict`)
```lua
--!strict
local Lighting = game:GetService("Lighting")

local function playImpactFrame(duration: number?, tint: Color3?)
	local dur = duration or 0.045
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "BloxillsImpactFrame"
	cc.Brightness = 0.25
	cc.Contrast = 1.6
	cc.Saturation = -1
	cc.TintColor = tint or Color3.fromRGB(255, 255, 255)
	cc.Parent = Lighting

	task.delay(dur, function()
		if cc.Parent then cc:Destroy() end
	end)
end

return playImpactFrame
```
