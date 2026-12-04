# Roblox Community Genre Blueprints

Deep execution checklists for the major Roblox community verticals.

---

## 1. Simulators & Collectors (Pet Sim / Grow a Garden / Training Sim Style)
- **Loop**: Action (train bench / shoot bow / mine / farm) → instant floating `+XP` & stat gain → sell or hatch rare animals/items → equip multipliers → cross biome gate (`Forest → Savanna → Desert → ...`).
- **Must-Have Systems**:
  - Contextual unlock banners (`NEW GEAR!`, `NEW BOW UNLOCKED!`) with 1-click Shop/Upgrade button.
  - 7-Day Daily Rewards + Online Playtime Gifts (`5m, 15m, 30m, 60m`) + Starter Pack countdown.
  - Index with rarity borders (Common → Secret/Rainbow) + completion buff (e.g., `+1 Equip Slot` at 50 discovered).
  - Fair monetization: `2× Cash`, `2× Luck`, `Auto-Train / Auto-Hatch`, `VIP`, `+Equip Slots`, Timed Boost Potions (`x1` HUD pills bottom-right).
  - Non-Humanoid client-interpolated pet/animal followers (zero server physics lag!).

## 2. Anime & Battlegrounds
- **Loop**: Spawn in arena → practice M1 4-hit combo + uppercut/downslam + 4 character moves → build Awakening bar → unleash cinematic Ultimate with custom camera & impact frames → climb Kills / Ranked ELO.
- **Must-Have Systems**:
  - Snappy R6 rig + `Action2/3/4` animation priority hierarchy + `GetMarkerReachedSignal` hitbox windows.
  - Server-validated `Shapecast`/bounding hitboxes + stun/ragdoll/iframes state machine (prevent infinite stunlocks with **Evasive / Ragdoll Cancel** on cooldown!).
  - Destructible arena debris (client-driven chunks + server timed regen).
  - Private Server+ / Free VIP commands (no cooldowns, dummy spawner — massive retention driver in the Battlegrounds community!).

## 3. Horror, Story & Cooperative Survival
- **Loop**: Lobby party queue (`MemoryStoreService` + `TeleportAsync` with `ReservedServerId`) → Atmospheric intro → Explore & solve diegetic objectives while evading audio/visual-telegraphed entities → Escape climax + Chapter badges.
- **Must-Have Systems**:
  - Smart patrol/investigate/chase AI using `PathfindingService` (`AgentCanJump`, `Costs` nav modifiers) + stuck-recovery fallback.
  - Spectator camera on death + Revive DevProduct (respecting balance) + Co-op flashlight/medkit teamwork.
  - Jumpscare / tension pacing (audio silence before spikes, never cheap ear-bleed loudness!).

## 4. FPS & Tactical Shooters
- **Loop**: Fast spawn → crisp gunplay (client-predicted bullet tracers + hitmarkers + headshot chime) → server lag-compensated raycast validation → streak rewards / weapon attachments & skins → rapid round rematch.
- **Must-Have Systems**:
  - Procedural spring viewmodel (sway, bob, ADS lerp, recoil kick, reload animations).
  - Strict server sanity checks (fire rate, magazine ammo, wall-bang LOS, max ping rewind window <= 250ms).
  - Mobile auto-fire / aim-assist toggle + customizable touch HUD layout!

## 5. Tower Defense & Strategy
- **Loop**: Lobby summon/loadout → Enter match pad (1–4 players) → Place & upgrade units along spline path → Survive escalating waves + Bosses → Earn Gems/Traits/Units.
- **Must-Have Systems**:
  - **Zero `Humanoid` enemies**: Store enemy progress `t ∈ [0, 1]` along waypoint spline on server (`Jecs` or flat array); client interpolates exact `CFrame` + plays walk anims! Easily runs 600+ simultaneous enemies at 60 FPS.
  - Server-authoritative placement validation (valid ground tag, minimum unit spacing, max placement cap, sufficient cash).
  - Clear visual upgrade ranges, DPS stats, targeting priority (`First`, `Last`, `Strongest`, `Closest`), and Wave Skip vote UI.

## 6. Obby, Parkour & Movement Games
- **Must-Have Systems**:
  - **Coyote Time (`0.12s`)** & **Jump Buffering (`0.12s`)** for forgiving, responsive platforming feel.
  - Crisp checkpoint VFX + ascending chime + instant respawn (`Players.RespawnTime = 0.25–0.5s` — NEVER force players to wait 5 seconds on an obby death!).
  - Client-side moving platforms / spinners synchronized by `workspace:GetServerTimeNow()` (zero choppy network-lagged conveyors!).
