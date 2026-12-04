---
name: bloxills-audio
description: >-
  Roblox Audio API architecture, mixing buses, spatial acoustics, and adaptive
  music skill. Covers `AudioPlayer`, `AudioEmitter`, `AudioListener`,
  `AudioDeviceOutput`, `Wire`, DSP buses (`AudioFader`, `AudioCompressor`,
  `AudioEqualizer`, `AudioReverb`), Settings sliders, and dynamic zone/combat
  BGM crossfades. Pair with `bloxills-sfx` for sound effects & Foley craft.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Audio — Modern Roblox Audio API & Game-Feel Sound Design

Audio delivers **50% of tactile game feel** at nearly zero GPU cost. Use this skill for **Audio Bus Architecture, Adaptive Music & Spatial Acoustics**, and pair with **`bloxills-sfx`** for layered combat/VFX/UI/Foley sound effects!

---

## 1. Modern Roblox Audio API Bus Architecture

Instead of scattering unmanaged `Sound` objects with arbitrary `Volume = 5`, route all audio cleanly through **3 Client Mixing Buses** (`AudioFader` → `AudioCompressor` → `AudioDeviceOutput`):

```text
[Music AudioPlayer A/B] ──Wire──▶ [MusicFader] ──┐
[UI AudioPlayer Pool]   ──Wire──▶ [UiFader]    ──┼──▶ [MasterCompressor] ──▶ [AudioDeviceOutput]
[3D AudioEmitter] ──(Spatial)──▶ [AudioListener] ─▶ [SfxFader] ──┘
```

- **Why this beats legacy `Sound` + `SoundGroup`**:
  - Zero clipping/ear-bleed during massive explosions or 10× coin pickups thanks to `AudioCompressor` (`Threshold = -6`, `Ratio = 6`).
  - Instant indoor muffling / underwater / pause-menu filter by tweening ONE `AudioEqualizer` (`HighGain = -24`, `MidGain = -8`) on the SFX/Music bus!
  - Clean user Settings sliders (`Music`, `SFX`, `UI`) simply map `0..1` linear slider to `AudioFader.Volume` (remember perceptual logarithmic curve: `volume = slider * slider`).

---

## 2. Tactile Sound Design Rules

1. **Pitch & Timing Randomization (Anti-Machine-Gun Rule)**:
   - Every repeated sound (footsteps, sword swings, coin chimes, XP reps, UI hovers) MUST randomize `PlaybackSpeed` between **`0.93 – 1.07`** (or climb gently up a musical scale on consecutive combo/pickup streaks: `1.00 → 1.06 → 1.12 → 1.19 → 1.26` for instant dopamine!).
2. **UI Micro-SFX Palette**:
   - **Hover**: Ultra-subtle soft tick (`Volume = 0.15`, short `< 40ms`).
   - **Click / Equip**: Crisp woody/glassy pop (`Volume = 0.35`).
   - **Purchase / Upgrade / Claim**: Warm harmonic chord chime + subtle coin clink.
   - **Error / Not Enough Cash**: Soft low muted double-thud (`Volume = 0.35` — never harsh ear-splitting buzzer!).
   - **Level Up / Rare Hatch**: Rising anticipation sweep → triumphant major fanfare sting!
3. **3-Layer Combat & Impact Audio**:
   - Stack **Transient Crack** (0–40ms snap) + **Body Thump** (low-mid punch) + **Material Tail** (metallic ring / flesh slash / arcane shimmer) so hits read powerfully even on tiny phone speakers!
4. **Concurrency Limiter (Anti-Clipping)**:
   - Track active instances per sound ID; enforce a per-ID cooldown (`>= 0.04s`) and max simultaneous voices (`<= 4` per ID) so hatching 8 eggs or firing a shotgun never blows out the player's speakers.
5. **Adaptive Music Crossfading**:
   - Use two `AudioPlayer` decks (`DeckA`, `DeckB`) wired to crossfading `AudioFader`s (`1.5–2.5s` smooth fade) when transitioning between Lobby, Biome zones, and Boss/Combat music!

---

## 3. Clean Client One-Shot 3D Audio Helper (`--!strict`)

```lua
--!strict
local function playSpatialOneShot(assetId: string, position: Vector3, volume: number?, pitchJitter: number?)
	local anchor = Instance.new("Part")
	anchor.Name = "AudioAnchor"
	anchor.Size = Vector3.one
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.CFrame = CFrame.new(position)

	local player = Instance.new("AudioPlayer")
	player.Asset = assetId
	player.Volume = volume or 0.8
	local jitter = pitchJitter or 0.06
	player.PlaybackSpeed = 1 + (math.random() * 2 - 1) * jitter
	player.Parent = anchor

	local emitter = Instance.new("AudioEmitter")
	emitter.DistanceAttenuation = { [10] = 1, [45] = 0.35, [95] = 0 }
	emitter.Parent = anchor

	local wire = Instance.new("Wire")
	wire.SourceInstance = player
	wire.TargetInstance = emitter
	wire.Parent = anchor

	anchor.Parent = workspace
	player:Play()

	player.Ended:Once(function()
		anchor:Destroy()
	end)
	-- Safety fallback if asset fails to load
	task.delay(15, function()
		if anchor.Parent then anchor:Destroy() end
	end)
end

return playSpatialOneShot
```

---

## 4. Anti-Patterns to Reject
- Playing UI or local footsteps on the Server (wasting network replication + lagging behind input).
- Stacking 30 identical coin pickup sounds in the same frame without throttling.
- Missing Settings mute/volume controls (many Roblox players listen to music or play in public).
- Hardcoding unlicensed copyrighted music IDs that get DMCA-muted live.
