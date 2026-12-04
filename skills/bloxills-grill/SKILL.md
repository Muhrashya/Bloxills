---
name: bloxills-grill
description: >-
  Matt Pocock-inspired design-tree grilling session for Roblox Studio & Luau.
  Inspects your project first, scores concepts, resolves
  architectural/visual/economy/security decisions in sharp frontier rounds with
  recommendations, and outputs `GDD-SPEC.md` and playable vertical slices.
license: MIT
metadata:
  author: Bloxills
  version: "1.0.0"
  inspired-by: "mattpocock/skills (grill-me / grilling / to-spec / to-tickets)"
---

# Bloxills Grill — Relentless Roblox Design Interrogation

Prevent wasted builds, broken data schemas, unscalable UI, and exploit-ridden rewrites. Never write a single line of Luau or spawn Studio instances for an underspecified system until every high-impact branch of the **Roblox Decision Tree** is resolved.

---

## Core Discipline (Adapted from Matt Pocock's `grilling` Engine)

1. **Agent Gathers Facts; User Makes Decisions**:
   - **BEFORE asking a single question**, inspect the workspace (`default.project.json`, `wally.toml`, `pesde.toml`, `src/`, existing scripts, or Studio game tree via MCP).
   - NEVER ask the user something you can read directly from their files (e.g., "Do you use Rojo or ProfileStore?" when `wally.toml` is right there).
2. **Map the Design Tree & Ask Only the Frontier**:
   - Model the idea as a tree of dependent decisions.
   - Present questions in **rounds of the current frontier**: ask **3–5 independent questions** whose prerequisites are already settled. Hold downstream questions (e.g., exact gacha pity math or UI widget layout) until upstream choices (genre loop, monetization model, art style) are locked.
3. **Numbered Options + Opinionated Roblox Recommendations**:
   - Every question MUST be numbered (`1.`, `2.`, `3.`), offer 2–4 concrete options, and lead with **`(Recommended)`** + a 1-line rationale rooted in 2026 Roblox platform realities (mobile share, DataStore limits, PolicyService, exploit surfaces).
   - Design rounds so the user can reply `"yes to all"`, `"1A, 2C, 3 default"`, or push back freely.
4. **Push Back Relentlessly on Hidden Roblox Traps**:
   - If the user proposes something dangerous or unscalable (client-authoritative damage, raw `DataStoreService:SetAsync` without session locking, paid lootboxes without `PolicyService`, unpooled server-side particles, monolithic `while wait()` loops, PC-only keybinds), **call it out directly** with the exact failure mode and a concrete alternative.
5. **Lock Canonical Vocabulary & Score Concepts (Ideation Mode)**:
   - When the user is pitching or comparing brand-new Roblox game ideas, score each concept **1–5** across: *First-30-Second Clarity*, *Core-Loop Repeatability*, *Social Retention*, *Progression Depth (beats the 2–3 hr Day-3 wall)*, *Mobile Fit*, *Fair Monetization*, *Live-Ops Potential*, and *Build Feasibility*. Reject or revise concepts scoring `< 4` on First-Session Clarity or Mobile Fit.
   - Lock fuzzy vocabulary into **ONE canonical term** project-wide (*"Is the soft currency `Cash`, `Coins`, or `Gold`? Pick one."*).
6. **Know When to Stop**:
   - Stop grilling the moment every branch affecting **data schema, security boundary, core loop, visual direction, and acceptance criteria** is resolved (typically 2–4 crisp rounds; never drag out trivial cosmetic minutiae).

---

## The 12-Branch Roblox Decision Tree

Walk only the branches relevant to the user's scope (full game = all relevant branches; single system like a Shop UI or Combat Skill = 3–5 relevant branches). See [references/roblox-grill-tree.md](./references/roblox-grill-tree.md) for exact probing questions per branch.

| # | Branch | Must-Resolve Decisions |
| :--- | :--- | :--- |
| 1 | **Core Loop & Genre** | 30-second loop, 10-minute session hook, multi-day retention, genre archetype (Simulator, Battlegrounds, RPG, FPS, Horror, Obby, Social, TD) |
| 2 | **Platforms & Input** | Mobile (Portrait/Landscape), PC, Console, VR; `InputActionSystem` bindings; touch layout priority |
| 3 | **Art Direction & Style** | Stud/Voxel Stylized, Glossy Simulator, Anime/Cel, Semi-Realistic PBR, Low-Poly, Horror Dark; Unified `LightingStyle` (`Soft` vs `Realistic`) |
| 4 | **UI Craft & Framework** | Native StyleSheets vs Fusion/Vide vs React-Lua; HUD density; diegetic Billboard/Surface UI; ViewportFrame previews |
| 5 | **Server Authority & Security** | Trust boundary, hit detection (server `Shapecast` vs lag-compensated client hint + server sanity check), anti-dupe mutexes |
| 6 | **Persistence & Data Schema** | `ProfileStore` schema keys, versioning, `OrderedDataStore` leaderboards, `MemoryStoreService` cross-server state, trade atomicity |
| 7 | **Economy & Monetization** | Currencies (soft/hard), faucets & sinks, progression formula, GamePasses vs DevProducts, `PolicyService` paid-random-item fallback |
| 8 | **World, Maps & Streaming** | Map footprint (studs), biome/zone progression, `StreamingEnabled` & `ModelStreamingMode`, Blender meshes vs modular parts |
| 9 | **Feel: Animation, VFX & Audio** | Rig type (R6/R15/Custom), hitstop/camera shake/trails, client-side VFX replication, modern Audio API SFX & music |
| 10 | **Operations & Admin** | Admin panel/Cmdr/Centurion, RBAC roles, `Players:BanAsync`, live-ops `ConfigService` tuning, `AnalyticsService` funnels |
| 11 | **Tech Stack & Repo** | Studio-only vs Rojo/Argon, Wally/Pesde, `--!strict`, Jecs ECS vs modular services, Blink/ByteNet vs typed Remotes |
| 12 | **Acceptance Criteria (Audit Contract)** | Concrete, testable "Done" criteria used later by `bloxills-audit` to verify 100% spec match |

---

## Round Output Format

Format every grilling round cleanly:

```markdown
### Grill Round <N> — <Frontier Focus>
*(Facts confirmed from project: <1-line summary or "Greenfield project">)*

**1. <Decision Title>**
- **A (Recommended):** <Concrete choice + why it fits Roblox>
- **B:** <Alternative + tradeoff>
- **C:** <Alternative + tradeoff>

**2. <Decision Title>**
...

Reply with `"yes to all"` to accept all recommendations, or specify overrides (e.g. `1B, 2A, 3: custom note`).
```

---

## Post-Grill Outputs (From Alignment to Execution)

Once the frontier is empty, offer/produce two clean artifacts depending on mode:

1. **Stateless Quick Grill** (small feature): Output a concise **Locked Decision Summary** (bullet table of decisions + explicit non-goals + acceptance checklist) and immediately hand off to the routed build skills.
2. **Full Spec & Milestone Mode** (new game or major system):
   - Write **`docs/GDD-SPEC.md`** containing: Vision & Core Loop, Locked Decisions Table, Data Schema, Security & Trust Boundaries, Economy & Compliance Rules, Visual/UI/Audio Direction, and a numbered **Acceptance Criteria Checklist (`AC-01`, `AC-02`, ...)** for `bloxills-audit`.
   - Slice into **`docs/MILESTONES.md`** (or `ROADMAP.md` / `roadmap/<slug>/` if `/setup-bloxills` configured a tracker) using **Vertical Tracer-Bullet Slices** (Milestone 1 = playable minimal vertical slice end-to-end; never "write all 20 UI screens before any server logic works"). Each slice states owned files, routed Bloxills skills, and verification proof.

## Next
- Build **Slice 1** immediately with **`/bloxills <slice 1 goal>`**, then verify end-to-end with **`/bloxills audit`** and a Studio playtest!
