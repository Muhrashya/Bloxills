# Roblox Grill Decision Tree — Deep Question Bank

Use these targeted probes during frontier rounds in `bloxills-grill`. Never dump this whole list at once — pick the 3–5 highest-leverage unresolved nodes at the current frontier.

---

## Branch 1: Core Loop & Genre Identity
- What does a player do in the **first 15 seconds** after spawning without reading a tutorial wall?
- What is the **dopamine micro-loop** (click/train/swing → immediate VFX + SFX + floating number → upgrade trigger) vs the **macro-loop** (unlock next biome/area, rebirth/prestige, rare collection index, PvP rank)?
- What happens when a player plays **solo** vs in a **full server** (Friend Boosts, co-op bosses, trading, PvP, leaderboards)?

## Branch 2: Platforms, Controls & Ergonomics
- Primary audience split: **Mobile-first** (landscape or portrait? thumb-zone action buttons?) vs **PC/Console competitive**?
- Which core actions need `InputActionSystem` mappings across Touch, Keyboard/Mouse, and Gamepad?
- Are there any hover-dependent UI tooltips that break on touch devices? (Recommend tap-to-inspect popovers.)

## Branch 3: Visual Direction & Reference Calibration
- Which visual pillar are we committing to?
  - **Stylized Stud/Simulator** (high-saturation vibrant world, chunky black-outlined glossy UI, bold gradients, celebratory confetti/starbursts)
  - **Anime / Battlegrounds** (crisp silhouettes, cel/toon rim lighting, stylized mesh slashes, impact frames, sleek angled dark HUD)
  - **Tactical / Sci-Fi / Minimal** (low-opacity dark glass UI, razor typography, diegetic world reticles, realistic PBR + `LightingStyle.Realistic`)
  - **Atmospheric Horror / Story** (tight sightlines, heavy `Atmosphere` haze, volumetric flashlight cones, minimal/diegetic HUD)
- Should lighting prioritize **frame rate (`PrioritizeLightingQuality = false`, `Soft`)** for mass mobile reach or **cinematic fidelity (`Realistic`, `PrioritizeLightingQuality = true`)**?

## Branch 4: UI Architecture & Live-Ops Surface
- Do we author UI as **Studio-designed instances + `StyleSheet`** (fastest artist iteration), **Fusion/Vide** (lean reactive Luau), or **React-Lua** (large team component system)?
- Which live-ops UI surfaces are in MVP? (Shop, Inventory/Index, Daily Rewards, Codes, Settings, Feedback, Quests, Trading, Admin Panel, World Billboard Prompts).

## Branch 5: Security & Anti-Exploit Boundary
- Which game actions are **server-exclusive** vs **client-predicted + server-verified**?
- For combat/projectiles: are we using **server-authoritative `Shapecast`/sweep** or **client-reported hit + server raycast/LOS/cooldown/speed sanity validation**?
- What are the highest-value **duplication vectors** (trading, gifting, dropping items, rapid-clicking purchase remotes, server-hop during save)?

## Branch 6: Database & Cross-Server State
- Does player state fit inside a single **session-locked `ProfileStore` document** (< 4 MB JSON limit, ideally < 100 KB), or do we also need `OrderedDataStore` (global leaderboards) and `MemoryStoreService` (matchmaking, auction house, cross-server party)?
- Do we need **schema versioning** (`SchemaVersion = 1`) and **GDPR deletion hooks** from Day 1? (Always recommend Yes.)

## Branch 7: Economy, Monetization & Compliance
- What are the **faucets** (how currency enters) and **sinks** (permanent drains: upgrades, rerolls, crafting, fees) to prevent late-game inflation?
- If the game has **eggs, crates, spins, or paid random items**:
  1. Are exact percentage odds displayed in UI?
  2. What is the **deterministic fallback** when `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted == true` (e.g., direct-purchase rotation or free-currency-only eggs)?
- Which Developer Products need **idempotent `ProcessReceipt` transaction logs** inside `ProfileStore`?

## Branch 8: Maps, Scale & Streaming
- What is the total map footprint? If > 1,500×1,500 studs or > 15k parts, `Workspace.StreamingEnabled = true` must be planned upfront (tagging critical models `Persistent` or `Atomic`, never assuming client scripts can `WaitForChild` across unloaded zones).
- Are zones **open-world connected** or **corridor/portal progression** (e.g., Forest → Savanna → Desert)?

## Branch 9: Animation, VFX & Audio Feel
- Character rig choice: **R6** (snappy classic/battlegrounds/simulator readability), **R15** (avatar catalog/layered clothing/IK), or **Custom Skinned Mesh**?
- What is the **client VFX budget** (max simultaneous active particles on low-graphics mobile + settings toggle for Reduced VFX)?
- Are we using the modern **Audio API (`AudioPlayer`/`AudioEmitter`/`Wire`)** for spatial/DSP control?

## Branch 10: Admin & Live-Ops
- Who gets admin privileges (Creator only, Group Rank thresholds, explicit UserId allowlist) and what tiers exist (Helper / Moderator / Admin / Owner)?
- Must every admin action be **server-verified + logged** with `Players:BanAsync` integration and rollback support?

## Branch 11: Codebase & Tooling Stack
- Workflow: **Rojo + Wally/Pesde + VS Code/Cursor** vs **Argon** vs **Roblox Studio Native + MCP**?
- Networking: Typed Remotes vs **Blink / ByteNet** (high-frequency combat/projectiles)?
- Architecture: **Modular Server/Client Services** vs **Jecs ECS** (high-entity simulations)?

## Branch 12: Auditable Acceptance Criteria Template
Lock 5–10 binary pass/fail statements before coding, e.g.:
- `AC-01`: Player completes full core loop (earn → upgrade → unlock) with zero console errors on Desktop and Mobile Simulator.
- `AC-02`: All RemoteEvents reject malformed types, `NaN`/`inf`, negative quantities, and out-of-range calls server-side.
- `AC-03`: `ProfileStore` retains currency/items across rejoin and prevents double-spend on rapid rejoin.
- `AC-04`: `PolicyService` hides paid random items and provides compliant fallback in Player Emulator restricted mode.
- `AC-05`: UI renders without overlap or clipped text at 16:9 desktop, 19.5:9 mobile landscape, and 4:3 tablet.
