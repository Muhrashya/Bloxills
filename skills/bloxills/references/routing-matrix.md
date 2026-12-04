# Bloxills Routing Matrix & Composite Chains (29 Skills)

---

## 1. Explicit Subcommand Shortcuts

| Invocation | Primary Skill | Purpose |
| :--- | :--- | :--- |
| `/setup-bloxills` or `/bloxills setup` | `setup-bloxills` | Bootstrap project `CLAUDE.md`/`AGENTS.md`, Studio vs Rojo mode, and `ROADMAP.md` |
| `/bloxills grill [topic]` | `bloxills-grill` | Game-idea scoring + Matt Pocock frontier interview → `GDD-SPEC.md` + slices |
| `/bloxills audit [path]` | `bloxills-audit` | Run `scripts/bloxills_audit.py` (50+ rules) + spec-match scorecard |
| `/bloxills texture [request]` | `bloxills-textures` | **Texture-First**: Realistic 4-map PBR, weathering decals, VFX smear/flipbook textures |
| `/bloxills lighting [request]` | `bloxills-lighting` | Unified Lighting (`Realistic`/`Soft`), Atmosphere, ColorCorrection, Bloom |
| `/bloxills map [request]` | `bloxills-maps` | Level layout, stud metrics, greyboxing, biomes, modular kits, streaming |
| `/bloxills object [request]` | `bloxills-objects` | Build 3D objects/props in Luau/Studio, `ProceduralModel`, `GeometryService` |
| `/bloxills sculpt [request]` | `bloxills-sculpting` | Blender sculpt/retopo/bake, tri budgets, MeshPart fidelity, EditableMesh |
| `/bloxills weather [request]` | `bloxills-weather` | Rain, storms, lightning, snow, GlobalWind, shelter raycasts, client volumes |
| `/bloxills optimize [request]` | `bloxills-optimization` | Optimize maps (`SLIM` LOD, draw calls, shadows, streaming) & runtime CPU/RAM/network |
| `/bloxills ui [request]` | `bloxills-ui` | UI archetypes, StyleSheets, popup/fade/slide/jelly animations, ViewportFrame, accessibility |
| `/bloxills anim [request]` | `bloxills-animation` | Rigging, smear frames, hitstop, procedural springs, IK, camera choreography |
| `/bloxills vfx [request]` | `bloxills-vfx` | Smear arcs/trails, impact frames, afterimages, Glass waves, craters, lightning, flipbooks, beams |
| `/bloxills sfx [request]` | `bloxills-sfx` | 4-stage SFX/Foley, combat/elemental/UI recipes, material footsteps, DSP sculpting, BGM ducking |
| `/bloxills audio [request]` | `bloxills-audio` | Modern Audio API buses (`AudioPlayer`/`Wire`/`AudioFader`), spatial acoustics, adaptive BGM |
| `/bloxills combat [request]` | `bloxills-combat` | Server-authoritative melee/ranged/abilities, status effects, parry/evasive |
| `/bloxills quests [request]` | `bloxills-quests` | Quests, achievements, Index/collections, Battlepass, Day-1/3/7 progression |
| `/bloxills physics [request]` | `bloxills-physics` | Spatial queries, `BindToCollisionSummaries`, constraints, vehicles, Server Authority |
| `/bloxills npc [request]` | `bloxills-npc-ai` | PathfindingService, modifiers/links, state machines, bosses, 500+ mob/pet scaling |
| `/bloxills input [request]` | `bloxills-input` | Input Action System (`InputContext`/`Action`/`Binding`), `PreferredInput`, haptics |
| `/bloxills match [request]` | `bloxills-matchmaking` | `TeleportAsync`, `ReservedServerId`, parties, queues, `MatchmakingService` |
| `/bloxills chat [request]` | `bloxills-chat` | `TextChatService`, `TextChannelWindow`, Quick Words, `TextService:FilterStringAsync` |
| `/bloxills economy [request]` | `bloxills-economy` | Progression curves, faucets/sinks, ProcessReceipt, PolicyService, Rewarded Ads |
| `/bloxills db [request]` | `bloxills-database` | ProfileStore, DataStore, OrderedDataStore, MemoryStore, MessagingService |
| `/bloxills security [request]` | `bloxills-security` | Anti-exploit, Remote validation, anti-dupe, Creator Store / Toolbox quarantine, bug hunting |
| `/bloxills admin [request]` | `bloxills-admin` | Admin dashboard UI, RBAC, Cmdr/Centurion/Conch, `BanAsync`, audit logs |
| `/bloxills arch [request]` | `bloxills-architecture` | Strict Luau, Rojo/Argon/Studio structure, Wally/Pesde, Jecs, Blink/ByteNet, Trove |
| `/bloxills genre [request]` | `bloxills-community` | All 10 Roblox community genre blueprints & front-page retention craft |

---

## 2. High-Value Composite Chains (Texture-First!)

| User Goal Pattern | Ordered Skill Chain |
| :--- | :--- |
| **"Build a realistic medieval castle / rainy city map"** | `bloxills-textures` (**PBR MaterialVariants FIRST!**) → `bloxills-lighting` (`Realistic` IBL) → `bloxills-maps` → `bloxills-weather` → `bloxills-optimization` |
| **"Build a realistic 3D weapon / shop stall / prop"** | `bloxills-textures` (**PBR SurfaceAppearance FIRST!**) → `bloxills-lighting` → `bloxills-objects` → `bloxills-optimization` |
| **"Build an anime katana combo with smear VFX, impact frames & SFX"** | `bloxills-security` → `bloxills-combat` → `bloxills-textures` (**Smear & Flipbook textures FIRST!**) → `bloxills-animation` (smear frames + hitstop) → `bloxills-vfx` (crescent smear + trails + impact frame) → `bloxills-sfx` (whoosh + 3-layer hit + BGM duck) |
| **"Make a glossy popup/jelly shop & daily rewards UI with SFX"** | `bloxills-economy` → `bloxills-security` → `bloxills-ui` (UiMotion + JellySpring) → `bloxills-vfx` → `bloxills-sfx` |
| **"Optimize my laggy Roblox map & fix mobile crashes"** | `bloxills-maps` → `bloxills-optimization` (`SLIM` LOD, streaming, draw calls, shadow pruning, OOM) → `bloxills-architecture` → `bloxills-audit` |
| **"Build a lobby + 4-player horror dungeon with monster AI & storms"** | `bloxills-matchmaking` → `bloxills-npc-ai` → `bloxills-textures` (FIRST!) → `bloxills-lighting` → `bloxills-maps` → `bloxills-weather` → `bloxills-sfx` → `bloxills-audio` |
| **"Check this Creator Store / Toolbox free model before using it"** | `bloxills-security` (quarantine & backdoor scan) → `bloxills-optimization` (clean collision/shadow/LOD) → `bloxills-audit` |
