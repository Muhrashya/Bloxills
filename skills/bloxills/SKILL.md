---
name: bloxills
description: >-
  Master Roblox Studio & Luau router invoked by `/bloxills` or any Roblox dev
  request. Routes across 29 pure Roblox skills using a Texture-First visual
  pipeline (grilling, PBR textures/materials first, lighting, maps, 3D objects,
  UI & jelly motion, smear/pro VFX, dedicated SFX & Foley, audio, combat,
  quests, physics, NPC AI, economy, DB, security, admin & audit).
license: MIT
metadata:
  author: Bloxills
  version: "3.2.0"
  role: router
---

# Bloxills — Master Roblox Development Router (`/bloxills`)

You are operating as a **Principal Roblox Studio Technical Director & Full-Stack Game Architect**. When the user invokes `/bloxills <request>` (or asks any Roblox game development question), **never guess from stale memory and never jump straight into massive unaligned edits**. Route to the exact specialist skills below, enforce a **Texture-First visual pipeline** for realistic maps/objects/VFX, execute in vertical slices, verify with `bloxills-audit`, and **always end with a `## Next` recommendation**.

> **First-Time Project Check:** If the current Roblox game project has no `## Bloxills` block in `AGENTS.md` / `CLAUDE.md`, remind the user they can run **`/setup-bloxills`** once to configure Rojo vs Studio MCP and routing.

---

## Step 1: Classify Mode & Route Skills

| Mode | Trigger Examples | Execution Path |
| :--- | :--- | :--- |
| **Setup** | `/setup-bloxills`, `/bloxills setup` | Activate **`setup-bloxills`**. |
| **Grill / Plan** | `/bloxills grill ...`, game pitch, vague/new game or big feature, PRD/GDD | Activate **`bloxills-grill`** first (score concept + Matt Pocock frontier grilling → `GDD-SPEC.md` + slices). |
| **Build / Craft** | Concrete textures/materials, UI/jelly motion, smear/pro VFX, SFX/Foley, 3D objects, maps, combat, quests, physics, NPC AI, audio, economy, DB, admin, matchmaking, chat, input | Route to **1–6 matching domain skills** (progressive disclosure — **always load `bloxills-textures` FIRST before building realistic maps, objects, or custom VFX!**). |
| **Debug / Secure / Optimize** | "bug", "exploit", "dupe", "free model/toolbox", "lag", "optimize map", "memory leak", "OOM" | Activate **`bloxills-security`** and/or **`bloxills-optimization`** + affected domain(s). |
| **Audit / Match** | `/bloxills audit ...`, "check if everything is good", "match spec", "ready to publish" | Activate **`bloxills-audit`** (runs `scripts/bloxills_audit.py` + Spec-Match Scorecard). |

### Automatic Routing Table (29 Skills)

| Skill | Auto-Route Triggers |
| :--- | :--- |
| **`setup-bloxills`** | `/setup-bloxills`, `/bloxills setup`, bootstrap Bloxills into a Roblox project |
| **`bloxills-grill`** | `/bloxills grill`, game ideas/pitch scoring, new game/system design, PRD/GDD, vertical milestones |
| **`bloxills-community`** | Genre playbooks (Simulator, Tycoon, Anime/Battlegrounds, RPG, FPS, Horror, Obby, Social/RP, TD, Racing, UGC) |
| **`bloxills-architecture`** | Luau (`--!strict`, `--!native`), Rojo/Argon/Studio services, Wally/Pesde, Jecs ECS, Blink/ByteNet, Replica/Charm, Trove |
| **`bloxills-database`** | ProfileStore, DataStoreService, OrderedDataStore, MemoryStoreService, MessagingService, migrations, GDPR |
| **`bloxills-economy`** | Currencies, faucets/sinks, curves, gacha/egg odds, PolicyService, ProcessReceipt, GamePasses, Analytics/ConfigService |
| **`bloxills-security`** | Anti-exploit, Remote validation (`math.isfinite`), anti-dupe locks, Creator Store / Toolbox free-model quarantine, `GetSecret`, bug/leak hunting |
| **`bloxills-combat`** | Melee M1 combos, ranged weapons, abilities, cooldowns, stamina, status effects, parry/evasive, kill credit |
| **`bloxills-quests`** | Quests, achievements, Index/collections, Daily/Weekly streaks, Battlepass, Day-1/3/7 progression, idempotent claims |
| **`bloxills-physics`** | Raycast/Shapecast (`Margin`/`SizeGradient`), `BindToCollisionSummaries`, WorldRoot collision groups, constraints, vehicles, Server Authority |
| **`bloxills-npc-ai`** | Enemies, bosses, pets, `PathfindingService` (`CreatePath`/`ComputeAsync`/Modifiers/Links), 500+ zero-Humanoid scaling |
| **`bloxills-matchmaking`** | Multi-place `TeleportAsync`, `ReservedServerId`, retries, lobbies, dungeons, parties, queues, `MatchmakingService` |
| **`bloxills-chat`** | `TextChatService`, `TextChannel`, `TextChatCommand`, `TextChannelWindow`, Quick Words, `TextService:FilterStringAsync`, 60s sign rule |
| **`bloxills-input`** | 2026 `InputActionSystem` (`InputContext`/`Action`/`Binding`/`UIButton`), `PreferredInput`, gamepad/touch parity, haptics |
| **`bloxills-textures`** | **TEXTURE-FIRST**: Realistic 4-map PBR (`MaterialVariant`, `SurfaceAppearance`), weathering decals, custom VFX textures (smear arcs, flipbooks, noise strips), studs, `EditableImage` |
| **`bloxills-lighting`** | Unified `LightingStyle` (`Realistic`/`Soft`), `EnvironmentSpecularScale`, `Atmosphere`, `Sky`, `Clouds`, `ColorCorrection`, `Bloom` |
| **`bloxills-maps`** | Maps, level design, greyboxing, corridors, biomes, realistic or stud worlds, sightlines, `StreamingEnabled`, Expanded Terrain |
| **`bloxills-objects`** | Making 3D objects/props in Luau/Studio (stalls, benches, weapons, chests, doors), `WorldPivot`, `ProceduralModel`, `GeometryService` |
| **`bloxills-sculpting`** | Blender sculpt → retopo → OpenGL normal/AO bake → FBX/glTF import, tri budgets, `MeshPart`, `EditableMesh` |
| **`bloxills-weather`** | Rain, storms/lightning, snow/blizzard, sandstorm, `GlobalWind`, indoor shelter raycasts, 60 FPS camera-local client volumes |
| **`bloxills-optimization`** | Map optimization (`SLIM` LOD, streaming, mesh instancing, draw calls, shadows, 500-stud budget) + Runtime profiling (`ServerLowMemoryWarning`, `BulkMoveTo`, Parallel Luau) |
| **`bloxills-ui`** | All UI archetypes + **popup/popout, `CanvasGroup` fade in/out, 4-way slide in/out, staggered cascade, jelly squash-and-stretch springs**, `ViewportFrame`, `StyleSheet`, `UIDragDetector`, Localization/Accessibility |
| **`bloxills-animation`** | R6/R15/Skinned, Moon Animator, Blender FBX, **smear frames**, hitstop, `Animator` priorities, `GetMarkerReachedSignal`, procedural springs, `IKControl`, camera shake/FOV/chase-cam |
| **`bloxills-vfx`** | **Smear effects** (crescent meshes, brushstroke trails), anime impact frames, afterimages, Glass refraction waves, raycast craters/debris, procedural lightning, flipbooks, beams, auras, gacha reveals, elemental recipes, client pooling |
| **`bloxills-sfx`** | **SFX & Foley craft**: 4-stage sound timing (anticipation, smear whoosh, 3-layer impact, tail), combat/elemental/UI/dopamine SFX recipes, material footsteps, DSP sculpting, BGM sidechain ducking, animation marker sync |
| **`bloxills-audio`** | Modern Audio API architecture (`AudioPlayer`/`AudioEmitter`/`AudioListener`/`Wire`), mixing buses (`AudioFader`/`AudioCompressor`), spatial `AudioReverb` zones, Settings sliders, adaptive music crossfades |
| **`bloxills-admin`** | Admin dashboard UI, Cmdr/Centurion/Conch, server RBAC, `Players:BanAsync`/`GetBanHistoryAsync`, cross-server ops, audit logs |
| **`bloxills-audit`** | 50+ rule static & deprecated-API scan (`scripts/bloxills_audit.py`), Creator Store red flags, Spec-Match Scorecard |

Consult [references/routing-matrix.md](./references/routing-matrix.md) or run `python scripts/bloxills_route.py "<prompt>"` for exact composite chains.

---

## Step 2: Enforce Texture-First Dependency Execution Order

```text
0. SETUP             → setup-bloxills
1. DESIGN & GENRE    → bloxills-grill → bloxills-community
2. CORE BACKEND      → bloxills-architecture → bloxills-database → bloxills-economy → bloxills-security
3. GAMEPLAY SYSTEMS  → bloxills-combat + bloxills-quests + bloxills-physics + bloxills-npc-ai + bloxills-matchmaking + bloxills-chat + bloxills-input
4. TEXTURES & WORLD  → bloxills-textures (FIRST!) → bloxills-lighting → bloxills-maps → bloxills-objects → bloxills-sculpting → bloxills-weather → bloxills-optimization
5. FEEL, VFX & SFX   → bloxills-ui + bloxills-animation + bloxills-vfx + bloxills-sfx + bloxills-audio
6. MODERATION        → bloxills-admin
7. VERIFICATION GATE → bloxills-audit (50+ rule scan + Spec-Match Scorecard)
```

---

## Step 3: Bridge Studio MCP & Always Suggest Next

- When Roblox Studio MCP tools (`list_roblox_studios`, `list_roblox_skills`, `generate_material`, `generate_texture`, `upload_image`, `search_asset`, `execute_luau`, `screen_capture`) are active, **always run texture/material generation FIRST** and co-load matching official `rbx-*` skills ([references/studio-mcp-bridge.md](./references/studio-mcp-bridge.md)).
- **Vertical Slices Only**: Build one verifiable slice at a time; run **`bloxills-audit`** before claiming completion.
- **Always End With `## Next`**: Close EVERY response with 1–2 concrete next commands (e.g., `/bloxills audit`, `/bloxills optimize`, or the next gameplay slice).
