# Bloxills

**29 pure Roblox Studio & Luau AI development skills — Texture-First realism, pro smear/VFX, dedicated SFX & Foley, zero bloat.**

Run **`/setup-bloxills`** once in your Roblox project, then ask for anything with **`/bloxills <request>`**. Bloxills automatically loads only the matching specialist skills in **Texture-First dependency order** (authoring PBR materials & custom VFX textures *before* building maps, objects, or particles), works in playable vertical slices, bridges **Roblox Studio MCP** (`rbx-*` skills) when connected, and verifies your game with a **50+ rule static & spec-match audit**.

Built on the open **Agent Skills (`SKILL.md`)** standard — works with **Claude.ai, Claude Code, Antigravity, Cursor, Windsurf, OpenAI Codex, ChatGPT, DeepSeek, Cline, Roo Code, GitHub Copilot, Gemini CLI**, **30 total agent targets**, and **Roblox Studio Assistant**.

---

## How It Works

```text
1. /setup-bloxills         → Detects Rojo vs Studio MCP & sets up project routing
2. /bloxills <anything>    → Auto-routes to matching Roblox skills (Textures FIRST for visuals!)
3. /bloxills audit         → Runs 50+ static security/API rules + spec-match scorecard
```

Every task uses **progressive disclosure** (only relevant skills are loaded) and ends with a **`## Next`** recommendation so you always know the next slice to build.

---

## Quick Start

Choose your AI tool:

### Claude.ai & Claude Desktop (Plugin Marketplace or ZIP)

**Option A — Add Marketplace (auto-syncs updates):**
1. Open **Settings → Customize → Plugins → Add marketplace**.
2. Paste:
   ```text
   https://github.com/Muhrashya/Bloxills.git
   ```
3. Click **Sync**, then enable **bloxills**.

**Option B — Upload Plugin ZIP:**
1. Download the repository ZIP from GitHub (**Code → Download ZIP**).
2. Open **Settings → Customize → Plugins → Upload a plugin** and upload the ZIP.

### Claude Code CLI

```text
/plugin marketplace add Muhrashya/Bloxills
/plugin install bloxills@bloxills
```

### Universal Skills CLI (Cursor, Codex, Windsurf, Antigravity, Copilot, etc.)

```bash
npx skills add Muhrashya/Bloxills
```

### Local Installer (Windows, macOS & Linux)

```powershell
git clone https://github.com/Muhrashya/Bloxills.git
cd Bloxills

# Windows (PowerShell) — installs all 29 skills for core agents globally
.\install.ps1 -Target core -Scope global

# Install into a single Roblox project
node scripts/bloxills.mjs install --target core --scope project --dest "C:\path\to\my-roblox-game"
```

```bash
# macOS / Linux (Bash)
./install.sh --target core --scope global
```

> Run `node scripts/bloxills.mjs agents` to see all **30 supported agent targets** (`scripts/agents.tsv`).

### ChatGPT, DeepSeek & Web Chats

Paste [adapters/universal/bloxills-universal-prompt.md](./adapters/universal/bloxills-universal-prompt.md) into a Custom GPT, Project Instruction, or system prompt, then start prompts with `/bloxills <request>`.

### Roblox Studio Assistant (MCP)

When **Roblox Studio MCP** is connected, Bloxills automatically pairs with Roblox's official `rbx-*` skills — generating PBR materials & VFX textures FIRST (`generate_material`, `generate_texture`, `upload_image`), finding clean SFX (`search_asset`), and verifying via screenshots & playtesting. See [adapters/roblox-studio/studio-mcp-sync.md](./adapters/roblox-studio/studio-mcp-sync.md).

---

## First Steps in Any Roblox Project

**1. Set up once:**
```text
/setup-bloxills
```

**2. Build with `/bloxills`:**

| Goal | Example Prompt |
| :--- | :--- |
| **Design & plan a new game** | `/bloxills grill I want to build a bow-hunting animal tycoon simulator` |
| **Build realistic worlds (Texture-First)** | `/bloxills build a realistic rainy stone courtyard with puddles and weathered wood` |
| **Build smear & pro anime effects** | `/bloxills build a katana combo with crescent smear effect, impact frames, and hit sfx` |
| **Design layered SFX & Foley** | `/bloxills sfx add material footsteps, sword clangs, whooshes, and coin streak chimes` |
| **Build animated UI** | `/bloxills make a glossy shop popup with fade in, slide in, and jelly springs` |
| **Create 3D props / objects** | `/bloxills make a bow shop stall with striped awning and ProximityPrompt` |
| **Fix lag & optimize maps** | `/bloxills optimize my map with SLIM LOD and fix mobile memory crashes` |
| **Check Toolbox / free models** | `/bloxills security scan this Creator Store free model for backdoors` |
| **Audit code & spec match** | `/bloxills audit ./src --spec ./docs/GDD-SPEC.md` |

---

## All 29 Roblox Skills

### Planning, Routing & Auditing (4)

| Skill | What It Covers |
| :--- | :--- |
| **`setup-bloxills`** | One-time project setup (Rojo/Argon vs Studio MCP + `## Bloxills` routing block) |
| **`bloxills`** | Master auto-router, Texture-First dependency ordering, vertical slicing, and Studio MCP bridge |
| **`bloxills-grill`** | Idea scoring + Matt Pocock-style frontier grilling into `GDD-SPEC.md` and slices |
| **`bloxills-audit`** | 50+ rule static scanner, 2026 deprecated API check, and Spec-Match Scorecard |

### Textures, World, 3D Objects & Optimization (7 — Texture-First!)

| Skill | What It Covers |
| :--- | :--- |
| **`bloxills-textures`** | **Run FIRST**: Realistic 4-map PBR (`MaterialVariant`, `SurfaceAppearance`), Organic anti-tiling, weathering decals, custom VFX textures (smear arcs, flipbooks, noise strips), studs, `EditableImage` |
| **`bloxills-lighting`** | Unified `LightingStyle` (`Realistic`/`Soft`), IBL reflections, `Atmosphere`, color grading presets, zone transitions |
| **`bloxills-maps`** | Stud metrics, biomes, sightlines, `StreamingEnabled`, `SLIM` LOD, Expanded Terrain |
| **`bloxills-objects`** | Luau/Studio 3D props, `Model`/`WorldPivot`, `ProceduralModel`, `GeometryService` CSG |
| **`bloxills-sculpting`** | Blender sculpt → retopo → UV/bake → FBX/glTF import, `MeshPart` budgets, `EditableMesh` |
| **`bloxills-weather`** | Rain, storms, lightning, snow, `GlobalWind`, indoor shelter raycasts, 60 FPS camera volumes |
| **`bloxills-optimization`** | `SLIM` LOD, draw-call/shadow/collision pruning, MicroProfiler, Luau Heap, OOM guard, Parallel Luau |

### UI, Animation, VFX, SFX & Audio (5)

| Skill | What It Covers |
| :--- | :--- |
| **`bloxills-ui`** | All UI archetypes, popup/fade/slide/staggered & jelly spring motion, `StyleSheet`, `UIDragDetector`, localization & accessibility |
| **`bloxills-animation`** | R6/R15/skinned rigs, **smear frames**, hitstop, procedural springs, `IKControl`, chase-cam & screen shake |
| **`bloxills-vfx`** | **Smear effects** (3D crescent meshes, brushstroke trails), anime impact frames, afterimages, `Glass` refraction waves, raycast craters/debris, procedural lightning, flipbooks, beams, auras, gacha reveals, elemental recipes |
| **`bloxills-sfx`** | **Dedicated SFX & Foley**: 4-stage sound timing (anticipation, smear whoosh, 3-layer impact, tail), combat/elemental/UI/streak recipes, material footsteps, DSP sculpting, BGM sidechain ducking, pooling |
| **`bloxills-audio`** | Modern Audio API buses (`AudioPlayer`/`AudioEmitter`/`AudioListener`/`Wire`/`AudioCompressor`), spatial `AudioReverb` zones, Settings sliders, adaptive music crossfades |

### Gameplay Systems (7)

| Skill | What It Covers |
| :--- | :--- |
| **`bloxills-combat`** | Server-authoritative melee/ranged/abilities, lag-tolerant hitboxes, status effects, parry/evasive |
| **`bloxills-quests`** | Data-driven quests, achievements, collection Index, battlepasses, Day-1/3/7 pacing |
| **`bloxills-physics`** | `Raycast`/`Shapecast` (`Margin`/`SizeGradient`), collision summaries, constraints, vehicles, Server Authority |
| **`bloxills-npc-ai`** | `PathfindingService`, modifiers/links, boss telegraphs, zero-Humanoid 500+ mob/pet crowds |
| **`bloxills-input`** | 2026 `InputActionSystem`, `PreferredInput`, gamepad deadzones/haptics, touch parity |
| **`bloxills-matchmaking`** | `TeleportAsync`, `ReservedServerId`, retry backoff, party queues, `MatchmakingService` |
| **`bloxills-chat`** | `TextChatService`, `TextChannelWindow`, Quick Words, fail-closed `TextService:FilterStringAsync` |

### Backend, Security, Economy & Genres (6)

| Skill | What It Covers |
| :--- | :--- |
| **`bloxills-architecture`** | `--!strict`/`--!native` Luau, Rojo/Argon/Studio services, Jecs ECS, Blink/ByteNet, `Trove`/`Janitor` |
| **`bloxills-database`** | `ProfileStore` session locking, `DataStore`/`OrderedDataStore`, `MemoryStore`, GDPR erasure |
| **`bloxills-economy`** | Currency curves, sinks/faucets, idempotent `ProcessReceipt`, `PolicyService`, `AnalyticsService`, `ConfigService` |
| **`bloxills-security`** | Zero-trust server authority, `math.isfinite`, anti-dupe mutexes, Creator Store free-model quarantine, `GetSecret`, bug/leak hunting |
| **`bloxills-admin`** | Server-enforced RBAC admin panels, Cmdr/Centurion/Conch, `Players:BanAsync`, tamper-proof audit logs |
| **`bloxills-community`** | Genre playbooks for Simulators, Tycoons, Anime, RPG, FPS, Horror, Obby, Roleplay, TD, Racing & UGC |

---

## CLI & Local Utilities

| Command | Purpose |
| :--- | :--- |
| `node scripts/bloxills.mjs list` | List all 29 skills, phases, and trigger aliases |
| `node scripts/bloxills.mjs agents` | List all 30 supported AI agent paths |
| `node scripts/bloxills.mjs route "<prompt>"` | Preview which skills `/bloxills` selects for a request |
| `node scripts/bloxills.mjs audit <path> [--spec GDD.md]` | Run the 50+ rule static security, API & spec-match scanner |
| `node scripts/bloxills.mjs install --target core --scope global` | Install skills & slash commands into local agents |
| `node scripts/bloxills.mjs validate` | Validate all `SKILL.md` files, Claude plugin limits, and adapters |
| `node scripts/bloxills.mjs export` | Regenerate the universal web prompt and Studio MCP payload |

---

## Built-In Roblox Standards (Late 2026)

- **Texture-First Visuals**: Author/register PBR `MaterialVariant`, `SurfaceAppearance`, and custom smear/flipbook VFX textures *before* placing geometry or particles.
- **Zero Client Trust**: Every Remote validates `typeof`, `math.isfinite`, ranges, cooldowns, and state server-side.
- **Strict Modern Luau**: `--!strict`, `task.*`, `workspace:RegisterCollisionGroup`, `Model:PivotTo()`, `Enum.ModelLevelOfDetail.SLIM`.
- **Safe Persistence & Purchases**: `ProfileStore` session locking, single idempotent `ProcessReceipt` (`PurchaseId`), and `PolicyService` checks.
- **Modern Engine APIs**: Unified `LightingStyle`, `InputActionSystem` + `PreferredInput`, `TextChatService` + fail-closed filtering, `TeleportAsync` + `ReservedServerId`, `Players:BanAsync`, `UIDragDetector`.
- **Performance & Mobile First**: Client-only VFX/SFX/Audio, `SLIM` LOD, `StreamingEnabled`, 44px+ touch targets, and `Trove`/`Janitor` cleanup.

---

## Repository Layout

```text
Bloxills/
├── .claude-plugin/       # Claude.ai / Claude Code plugin & marketplace manifests
├── .agents/              # Universal Agent Skills registry
├── skills/               # 29 focused Roblox skills (SKILL.md + references/)
├── adapters/             # Slash commands, rules, web prompt & Studio MCP sync
├── scripts/              # CLI (bloxills.mjs), router, 50+ rule auditor, validator & exporter
├── install.ps1           # Windows installer
├── install.sh            # macOS / Linux installer
└── manifest.json         # Canonical 29-skill metadata & Texture-First phase ordering
```

---

## License

MIT — see [LICENSE](./LICENSE).
