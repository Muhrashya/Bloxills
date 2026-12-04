---
name: bloxills-sfx
description: >-
  Dedicated Roblox SFX and Foley sound design skill. Covers 4-stage sound timing
  (anticipation, smear whoosh, 3-layer impact punch/crack/material, tail),
  combat/weapon/elemental/UI/dopamine SFX recipes, surface-aware footsteps,
  DSP sculpting (`AudioPitchShifter`, `AudioEqualizer`, `AudioDistortion`,
  `AudioReverb`, BGM sidechain ducking), animation marker sync, and pooling.
license: MIT
metadata:
  author: Bloxills
  version: "3.2.0"
---

# Bloxills SFX — Sound Design, Foley & Layered Effect Craft

Great SFX delivers **half of the perceived weight, speed, and realism** of every sword slash, explosion, smear frame, footstep, and button click. One flat stock sound played at constant pitch feels dead; **layered, animation-synced, DSP-shaped, pitch-varied SFX** feels AAA.

Pair with **`bloxills-audio`** for mixing buses (`MusicFader`/`SfxFader`/`UiFader` → `AudioCompressor` → `AudioDeviceOutput`), spatial `AudioListener` acoustics, and adaptive music.

---

## 1. The 4-Stage SFX Choreography Rule (Match VFX & Animation Frame-for-Frame)

Never drop a single sound on button press and call it done. Every hero action, ability, weapon swing, or gacha reveal should follow the **4-stage timing envelope** bound directly to `AnimationTrack:GetMarkerReachedSignal(...)` (zero fragile `task.wait` guesses!):

| Stage | Timing Lock | Sound Design Goal | Example (Katana Slash / Heavy Finisher) |
| :--- | :--- | :--- | :--- |
| **1. Anticipation / Telegraph** | Wind-up start (`Windup` marker) | Signal weight & warn opponent | Steel sheath ring / bowstring creak / low rising energy hum (`PlaybackSpeed` tween `0.8 → 1.25`) |
| **2. Motion / Smear Whoosh** | Peak swing (`SmearStart` marker) | Sell speed & air displacement | Tight filtered air-cut whoosh pitched to weapon weight (light blade `1.15–1.35`, greatsword `0.65–0.85`) |
| **3. Contact Impact (3-Layer Stack)** | Hit frame (`HitStart` / server hit) | Punch on BOTH headphones & phone speakers | **Sub-Bass Thump** (`40–90 Hz`) + **Transient Crack/Crunch** (`500 Hz–3 kHz`) + **Material Ring/Element Tail** (`3–10 kHz`: metallic clang, wet flesh, ice shatter, fire flare) |
| **4. Tail & World Reaction** | Follow-through / debris settle | Ground the effect in the world | Crumbling rock debris, crackling embers, sword flick/sheath click, brief room `AudioReverb` decay |

> **Anime / Legendary Impact Secret — The 0.06s Silence Beat + BGM Sidechain Duck**: Right before a massive Ultimate impact or Legendary/Secret hatch reveal, drop a **50–90 ms micro-silence** and duck `MusicFader.Volume` by `-6 to -10 dB` for `0.25–0.40s` when the impact hits — the explosion will feel **3× louder** without clipping speakers!

---

## 2. Core Roblox SFX Craft Recipes

Full parameter tables, DSP chains, and drop-in `--!strict` `SfxEngine` code live in [references/sfx-recipes-and-layering.md](./references/sfx-recipes-and-layering.md).

### A. Combat, Weapons & Smear Actions
- **Light M1 Combo**: Rapid escalating pitch per combo step (`Hit 1: 0.96`, `Hit 2: 1.03`, `Hit 3: 1.10`, `Finisher: 0.78` heavy drop + bass layer!) so players HEAR combo rhythm effortlessly.
- **Parry / Perfect Block**: Sharp high-harmonic metallic bell/clang (`PlaybackSpeed = 1.05–1.18`) + tight sub-thump + `0.08s` hitstop audio pitch-dip (`1.0 → 0.55 → 1.0`).
- **Ranged / Projectiles**: Split into **3 distinct events** — Draw/Charge (looping creak/hum), Release (bow twang / gun transient crack + mechanical bolt), and Doppler/Impact (whistling pass-by + surface-specific thud/clang).

### B. Elemental & Environmental Effects
- **Fire**: Low roaring rumble + crisp high crackle + sharp ignition puff on burst.
- **Lightning / Electric**: Instant sharp dry snap (`0ms`) + buzzy electrical arc hum + **distance-delayed thunder** (`delay = (pos - camPos).Magnitude / 340` seconds!).
- **Ice / Crystal**: High glassy chime + brittle crystalline crunch + sharp shatter spray.
- **Void / Gravity / Distortion**: Base whoosh routed through **`AudioPitchShifter (Pitch = 0.55)` + `AudioChorus` + `AudioReverb`** for uncanny sub-bass warp!
- **Surface-Aware Footsteps & Debris**: Raycast downward on `Footstep` animation marker, read `RaycastResult.Material`, and play from per-material sound pools (`Grass`, `Dirt`, `Wood`, `Stone`, `Metal`, `Sand`, `Water`, `Snow`) with randomized `PlaybackSpeed (0.92–1.08)` and volume scaled by walk/sprint/fall velocity!

### C. UI & Dopamine Micro-SFX
- **Hover**: Barely audible crisp tick (`Volume = 0.12–0.18`, `< 40ms`).
- **Click / Equip / Tab**: Clean tactile pop or wooden/glass click (`Volume = 0.30–0.40`).
- **Coin / XP / Streak Escalator**: Climb a musical pentatonic/major scale on consecutive pickups within `1.2s` (`1.00 → 1.06 → 1.12 → 1.19 → 1.26 → 1.33 → 1.41`) and reset smoothly after pause — instant dopamine!
- **Insufficient Cash / Locked**: Soft muted double-thud (`Volume = 0.30`, low-passed) — NEVER harsh ear-splitting error buzzers!

---

## 3. DSP Sculpting: Turn 1 Base Sound Into 10 Realistic Variations

Use Roblox's modern **`AudioPlayer` + `Wire` + DSP nodes** instead of hunting 50 nearly identical audio files:
- **Heavy / Boss Scale**: `AudioPitchShifter (Pitch = 0.65–0.78)` + `AudioEqualizer (LowGain = +5, HighGain = -4)`.
- **Hitstop / Slow-Motion Time Dilation**: Tween `AudioPlayer.PlaybackSpeed` (`1.0 → 0.3 → 1.0`) + briefly drop `AudioEqualizer.HighGain` to `-18` during impact freezes or anime Ultimates.
- **Subtle Saturation / Impact Grit**: `AudioDistortion (Level = 0.15–0.30)` on heavy explosions or bass drops (never exceed `0.45` or phone speakers clip!).
- **Indoor / Cave / Underwater Realism**: Raycast ceiling/water state → smoothly tween `AudioReverb` (`DecayTime = 1.8`, `WetLevel = -12`) inside caves/halls or `AudioEqualizer` low-pass (`HighGain = -24, MidGain = -10`) underwater or through walls!
- **Sourcing Clean Assets (Studio MCP)**: When connected to Studio MCP, use `search_asset` to inspect verified Creator Store audio assets and ALWAYS configure `AudioPlayer.Asset` (NEVER deprecated `AssetId`) with preloaded pooling and `DistanceAttenuation` curves!

---

## 4. Non-Negotiable SFX Engineering Rules
- **100% Client-Side Playback**: Server sends tiny `{ SfxId, Position, Intensity, Seed }` triggers to nearby clients; clients play from a **pooled `AudioPlayer` + `AudioEmitter` cache** (zero server sound spam, zero lag!).
- **Strict Anti-Machine-Gun & Anti-Clipping**:
  - Randomize `PlaybackSpeed` (`±5–8%`) and `Volume` (`±6%`) on every repeated sound.
  - Enforce **per-SFX-ID cooldown (`>= 0.04s`)** and **max concurrent voices (`<= 4` per ID)** so shotgun blasts, 10× coin pickups, or multi-egg hatches NEVER blow out speakers.
- **Distance Roll-Off Curves**: Explicitly tune `AudioEmitter.DistanceAttenuation` per sound class — footsteps (`0..35` studs), melee (`0..75` studs), explosions/ultimates (`0..220` studs) — so distant fights never drown out local gameplay!
