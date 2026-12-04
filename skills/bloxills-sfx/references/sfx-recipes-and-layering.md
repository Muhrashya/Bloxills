# Roblox SFX Recipes, DSP Chains & Client Pooled SfxEngine

---

## 1. Quick-Reference SFX Mix & Distance Table

| SFX Class | Target `Volume` | `PlaybackSpeed` Jitter | `DistanceAttenuation` (Studs) | Key DSP / Layering |
| :--- | :---: | :---: | :---: | :--- |
| **UI Hover / Click** | `0.15 / 0.35` | `±0.04` | 2D (`UiFader`) | Short `< 60ms`, crisp high-mid transient |
| **XP / Coin Streak** | `0.38` | Musical steps (`1.00 → 1.41`) | 2D (`UiFader`) | Reset streak after `1.2s` idle |
| **Footsteps (Material)** | `0.22–0.42` | `±0.08` | `{[4]=1, [18]=0.3, [38]=0}` | Raycast `Material` → per-surface pool |
| **Smear / Blade Whoosh** | `0.55–0.70` | `±0.07` (scale by weight) | `{[8]=1, [35]=0.4, [70]=0}` | Band-pass air cut synced to `SmearStart` marker |
| **Melee Hit (3-Layer)** | `0.75–0.95` | `±0.06` (+ combo step) | `{[10]=1, [45]=0.35, [90]=0}` | Sub-thump + crack + material ring |
| **Parry / Perfect Guard** | `0.90` | `1.05–1.16` | `{[12]=1, [55]=0.4, [110]=0}` | Sharp metallic bell + brief `-5 dB` BGM duck |
| **Heavy Ultimate / Explosion** | `1.00` | `±0.04` | `{[20]=1, [90]=0.45, [220]=0}` | `0.06s` pre-hit silence + `-8 dB` BGM duck + `AudioDistortion (0.2)` |
| **Thunder / Ambient Storm** | `0.65–0.90` | `0.85–1.05` | Delayed by `dist / 340` s | Low-boost `AudioEqualizer` + long `AudioReverb` |

---

## 2. Production Client `SfxEngine` (`--!strict`)

Supports **layered sound recipes**, **per-ID spam cooldown**, **max voice capping**, **musical streak pitch scaling**, **material footsteps**, and **sidechain BGM ducking** using Roblox's modern `AudioPlayer` + `AudioEmitter` + `Wire` API:

```lua
--!strict
local TweenService = game:GetService("TweenService")

export type SfxLayer = {
	Asset: string,
	Volume: number?,
	Pitch: number?,
	PitchJitter: number?,
	Delay: number?,
	Distortion: number?,
}

export type SfxRecipe = {
	Layers: { SfxLayer },
	Cooldown: number?,
	MaxVoices: number?,
	Attenuation: { [number]: number }?,
	DuckMusicDb: number?, -- e.g. 0.35 multiplier during hero impact
	DuckDuration: number?,
}

local SfxEngine = {}
local lastPlayedAt: { [string]: number } = {}
local activeVoices: { [string]: number } = {}
local streakState: { [string]: { Count: number, LastTime: number } } = {}

local PENTATONIC_PITCHES = { 1.00, 1.06, 1.12, 1.19, 1.26, 1.33, 1.41, 1.50 }
local musicFaderRef: AudioFader? = nil
local uiFaderRef: AudioFader? = nil
local baseMusicVolume = 0.5

function SfxEngine.BindBuses(musicFader: AudioFader?, uiFader: AudioFader?, defaultMusicVol: number?)
	musicFaderRef = musicFader
	uiFaderRef = uiFader
	if defaultMusicVol then
		baseMusicVolume = defaultMusicVol
	end
end

local function duckMusic(targetScale: number, duration: number)
	if not musicFaderRef then return end
	local fader = musicFaderRef
	TweenService:Create(fader, TweenInfo.new(0.04, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Volume = baseMusicVolume * targetScale,
	}):Play()
	task.delay(duration, function()
		if fader.Parent then
			TweenService:Create(fader, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Volume = baseMusicVolume,
			}):Play()
		end
	end)
end

local function playLayer(recipeId: string, layer: SfxLayer, position: Vector3?, pitchMult: number, attenuation: { [number]: number }?)
	local jitter = layer.PitchJitter or 0.05
	local speed = (layer.Pitch or 1) * pitchMult * (1 + (math.random() * 2 - 1) * jitter)

	local container: Instance
	local targetNode: Instance

	if position then
		local anchor = Instance.new("Part")
		anchor.Name = "Sfx_" .. recipeId
		anchor.Size = Vector3.one
		anchor.Transparency = 1
		anchor.Anchored = true
		anchor.CanCollide = false
		anchor.CanQuery = false
		anchor.CanTouch = false
		anchor.CFrame = CFrame.new(position)

		local emitter = Instance.new("AudioEmitter")
		emitter.DistanceAttenuation = attenuation or { [10] = 1, [45] = 0.35, [95] = 0 }
		emitter.Parent = anchor

		container = anchor
		targetNode = emitter
	else
		local folder = Instance.new("Folder")
		folder.Name = "UiSfx_" .. recipeId
		container = folder
		targetNode = uiFaderRef or workspace
	end

	local player = Instance.new("AudioPlayer")
	player.Asset = layer.Asset
	player.Volume = layer.Volume or 0.8
	player.PlaybackSpeed = math.clamp(speed, 0.25, 3.0)
	player.Parent = container

	local sourceOut: Instance = player
	if layer.Distortion and layer.Distortion > 0 then
		local dist = Instance.new("AudioDistortion")
		dist.Level = math.clamp(layer.Distortion, 0, 0.45)
		dist.Parent = container
		local w1 = Instance.new("Wire")
		w1.SourceInstance = player
		w1.TargetInstance = dist
		w1.Parent = container
		sourceOut = dist
	end

	local wire = Instance.new("Wire")
	wire.SourceInstance = sourceOut
	wire.TargetInstance = targetNode
	wire.Parent = container

	container.Parent = if position then (workspace:FindFirstChild("ClientAudio") or workspace) else (uiFaderRef or workspace)
	activeVoices[recipeId] = (activeVoices[recipeId] or 0) + 1
	player:Play()

	local cleaned = false
	local function cleanup()
		if cleaned then return end
		cleaned = true
		activeVoices[recipeId] = math.max(0, (activeVoices[recipeId] or 1) - 1)
		if container.Parent then container:Destroy() end
	end

	player.Ended:Once(cleanup)
	task.delay(12, cleanup)
end

function SfxEngine.Play(recipeId: string, recipe: SfxRecipe, position: Vector3?, pitchMult: number?)
	local now = os.clock()
	local cooldown = recipe.Cooldown or 0.045
	if lastPlayedAt[recipeId] and (now - lastPlayedAt[recipeId]) < cooldown then
		return
	end
	local maxVoices = recipe.MaxVoices or 4
	if (activeVoices[recipeId] or 0) >= maxVoices then
		return
	end
	lastPlayedAt[recipeId] = now

	if recipe.DuckMusicDb and recipe.DuckDuration then
		duckMusic(recipe.DuckMusicDb, recipe.DuckDuration)
	end

	local mult = pitchMult or 1
	for _, layer in recipe.Layers do
		local delaySec = layer.Delay or 0
		if delaySec > 0 then
			task.delay(delaySec, function()
				playLayer(recipeId, layer, position, mult, recipe.Attenuation)
			end)
		else
			playLayer(recipeId, layer, position, mult, recipe.Attenuation)
		end
	end
end

function SfxEngine.PlayStreak(recipeId: string, recipe: SfxRecipe, resetWindow: number?)
	local now = os.clock()
	local state = streakState[recipeId]
	if not state or (now - state.LastTime) > (resetWindow or 1.2) then
		state = { Count = 1, LastTime = now }
		streakState[recipeId] = state
	else
		state.Count = math.min(state.Count + 1, #PENTATONIC_PITCHES)
		state.LastTime = now
	end
	SfxEngine.Play(recipeId, recipe, nil, PENTATONIC_PITCHES[state.Count])
end

return SfxEngine
```

---

## 3. Surface-Material Footstep Resolver (`--!strict`)

```lua
--!strict
local MATERIAL_GROUPS: { [Enum.Material]: string } = {
	[Enum.Material.Grass] = "Grass",
	[Enum.Material.LeafyGrass] = "Grass",
	[Enum.Material.Mud] = "Dirt",
	[Enum.Material.Ground] = "Dirt",
	[Enum.Material.Sand] = "Sand",
	[Enum.Material.Snow] = "Snow",
	[Enum.Material.Wood] = "Wood",
	[Enum.Material.WoodPlanks] = "Wood",
	[Enum.Material.Metal] = "Metal",
	[Enum.Material.DiamondPlate] = "Metal",
	[Enum.Material.CorrodedMetal] = "Metal",
	[Enum.Material.Water] = "Water",
}

local function getSurfaceSfxGroup(material: Enum.Material): string
	return MATERIAL_GROUPS[material] or "Stone"
end

return getSurfaceSfxGroup
```
