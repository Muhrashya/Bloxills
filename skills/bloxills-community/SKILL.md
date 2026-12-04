---
name: bloxills-community
description: >-
  Roblox community genre playbooks and retention loops across Simulators,
  Tycoons, Anime/Battlegrounds, RPG, FPS, Horror, Obby, Social/Roleplay, Tower
  Defense, Racing, and UGC — covering onboarding, social multipliers, discovery
  KPIs, and player expectations.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
---

# Bloxills Community — Every Roblox Genre, Retention Loop & Creator Standard

Roblox is not one monolithic game audience — a Battlegrounds player expects completely different camera feel, UI grammar, and monetization than a Cozy Simulator or Horror player. Match every community's **unspoken standards** so players immediately feel "this dev actually plays Roblox!"

---

## 1. Universal Front-Page Retention Mechanics (Every Genre)

Regardless of genre, top-performing 2026 Roblox experiences nail these **6 retention pillars**:
1. **Zero-Friction First 15 Seconds**: Drop the player into motion/action immediately — NEVER force a 6-page tutorial popup on join! Use glowing floor rings, world arrows, and subtle top hints (`"Hold E to Train"`, `"Click to Swing"`).
2. **Visible Next Milestone**: Always show how close the player is to the next dopamine unlock (`"Desert in 13 levels"`, `"Bows 3 / 102"`, `"500 / 750 Cash for Cherry Bench"`).
3. **Social Multipliers**: Friend Boosts (`+10%` per friend), Co-op World Bosses, Shared Lobby Leaderboards, Trading/Gifting, and in-world `INVITE FRIEND` NPC stands organically lift Roblox's Home Recommendation algorithm!
4. **Live-Ops Cadence & Anticipation**: In-world **`UPDATE + NEW MAP IN 4d 4h 4m`** countdown boards, Weekend 2× Luck / Admin Abuse live events, Promo Codes (`Settings → Codes`), and an in-game **Feedback modal** (`0/500` chars) build fiercely loyal communities.
5. **Collection & Completionism**: An **Index** (Pets, Weapons, Fish, Skins, Emotes, Badges) with silhouette previews (`???`), rarity tiers, shiny/gold/rainbow variants, and Index completion perks keeps veterans playing long after max level.
6. **Discovery Metrics Awareness**: Roblox's algorithm heavily weights **Day-1 / Day-7 Retention**, **Average Session Time**, **Qualified Play-Through Rate (QPRT)**, **Crash Rate**, and **ARPPU / Payer Conversion** — design every system to respect player time and device stability!

---

## 2. All 10 Roblox Community Genres at a Glance

See [references/genre-blueprints.md](./references/genre-blueprints.md) for full system checklists, monetizable perks, and pitfall avoidance for each genre:

| Community Genre | Core Hook | Signature Craft Priorities |
| :--- | :--- | :--- |
| **1. Simulators / Collectors / Clickers** | Train/farm → big numbers → hatch/collect → unlock next biome → rebirth | Glossy stroked UI, floating `+XP`/`LEVEL UP!`, stud/vibrant biomes, gacha reveals, Index, Daily Rewards, Auto-Hatch/Auto-Train |
| **2. Tycoons (Plot & Classic)** | Claim plot → dropper/collector loop → build base → prestige/visit friends | Clean plot streaming, animated build-pop tweens, tactile cash pads, clear visual progression from bare plot to mega-base |
| **3. Anime / Battlegrounds / Fighting** | M1 combos, 4 skills + Awakening ult, dashes, parries, finishers, leaderboard kills | R6 snappy animations, hitstop + impact frames, client mesh slash VFX, Blink/ByteNet low-latency combat, zero-lag central bowl |
| **4. RPG / Dungeon / Open-World** | Quests, classes/builds, boss raids, loot drops, crafting, party instances | `StreamingEnabled` regions, instanced boss arenas (`TeleportAsync` + `ReservedServerId`), crisp stat comparison UI, telegraphed boss AoEs |
| **5. FPS / Tactical / Extraction** | Gunplay, recoil springs, movement tech, loadout progression, tight 3-lane maps | Procedural CFrame viewmodels, client-predicted hitmarkers + server lag-comp sanity, crisp dark-glass HUD, killfeed, footsteps |
| **6. Horror / Story / Survival** | Exploration, puzzles, monster AI/chase loops, coop revives, chapters | Realistic lighting + Atmosphere fog, minimal diegetic HUD, spatial AudioReverb, looping chase geometry, zero pitch-black frustration |
| **7. Obby / Parkour / Movement** | Flow state, responsive jumps, momentum/wallrun/grapple, checkpoints, time trials | Ultra-reliable client physics, coyote time & jump buffering, crisp checkpoint chimes, ghost replays, stage-skip DevProduct |
| **8. Social / Roleplay / Hangout** | Avatar customization, houses/jobs/vehicles, emotes, voice/spatial chat | R15 + Avatar Editor API, clean proximity interactions, zero intrusive UI clutter, soft warm lighting, rich prop animations |
| **9. Tower Defense / Strategy** | Wave planning, unit gacha/upgrades, placement grids, co-op maps, endless mode | `Jecs` ECS for 500+ non-Humanoid enemies, crisp range-circle placement preview, 2× speed toggle, lobby matchmaking elevators |
| **10. Vehicle / Racing / Physics** | Tuning, drifting, chassis feel, open highways or tracks, car collection | Custom `RayCast` suspension or tuned `Constraints`, engine RPM `AudioPitchShifter`, dynamic chase-cam FOV, speedometer HUD |

---

## 3. Community Polish Standards (The "Small Things" Players Notice)
- **Settings Panel**: Music slider, SFX slider, Reduced VFX toggle, Hide Other Players' Pets/Effects toggle, Trade Requests toggle (All / Friends / Off), Codes box, Feedback box.
- **Loading Screen**: Fast, skippable after critical assets (`ContentProvider:PreloadAsync` ONLY on initial lobby/UI assets — never block join for 30 seconds preloading every map mesh!).
- **Respect Roblox Policies**: Filter all user-generated text (pet names, signs, feedback, guild names) via **`TextService:FilterStringAsync`**, comply with `PolicyService`, and respect `BadgeService` award throttling.
