<!--
Canonical `## Bloxills` block injected into project CLAUDE.md / AGENTS.md / GEMINI.md
by `/setup-bloxills`. Update in place on re-run; never duplicate.
-->

## Bloxills

This project uses the **Bloxills** 29-skill Roblox development suite. Route every Roblox Studio / Luau request through **`/bloxills`** (`skills/bloxills/SKILL.md`) instead of improvising.

### Golden Rules

1. **Build in Vertical Slices**: Never build an entire game in one giant pass. Grill ideas (`bloxills-grill`) → lock `docs/GDD-SPEC.md` → build ONE playable slice at a time → verify with `bloxills-audit` & Studio playtest.
2. **Zero Client Trust & Late-2026 Roblox APIs**: Currency, inventory, combat damage, purchases, rewards, chat filtering, and admin actions are strictly server-authoritative from Slice 1. Always use `--!strict`, `task.*`, Unified `LightingStyle`, `workspace:RegisterCollisionGroup`, `Model:PivotTo()`, `Enum.ModelLevelOfDetail.SLIM`, `TeleportAsync` + `ReservedServerId`, `TextChatService` + `TextService:FilterStringAsync`, `ProfileStore`, `PolicyService`, idempotent `ProcessReceipt`, `Players:BanAsync`, `UIDragDetector`, and mobile-first UI.
3. **Always Suggest the Next Skill**: End EVERY completed task with a crisp **`## Next`** line recommending the logical next `/bloxills` command.

### Lifecycle Map (29 Pure Roblox Skills — Texture-First)

1. **Setup & Design** — `setup-bloxills`, `bloxills-grill` (`docs/GDD-SPEC.md` + vertical slices), `bloxills-community` (10 genre playbooks)
2. **Core Architecture & Backend** — `bloxills-architecture`, `bloxills-database` (`ProfileStore`), `bloxills-economy` (`ProcessReceipt`/`PolicyService`), `bloxills-security` (anti-exploit + Toolbox quarantine + bug hunting), `bloxills-admin` (`Players:BanAsync`)
3. **Gameplay Systems** — `bloxills-combat`, `bloxills-quests`, `bloxills-physics`, `bloxills-npc-ai`, `bloxills-input` (`InputActionSystem`), `bloxills-matchmaking` (`TeleportAsync`), `bloxills-chat` (`TextChatService`)
4. **Textures & World (Texture-First!)** — `bloxills-textures` (FIRST!) → `bloxills-lighting` → `bloxills-maps` → `bloxills-objects` → `bloxills-sculpting` → `bloxills-weather` → `bloxills-optimization` (`SLIM` LOD + profiling)
5. **UI, Feel, VFX, SFX & Audio** — `bloxills-ui` (archetypes + popup/fade/slide/jelly motion), `bloxills-animation` (smear frames + hitstop), `bloxills-vfx` (smears, impact frames, afterimages, craters, lightning), `bloxills-sfx` (layered Foley & DSP), `bloxills-audio` (buses & BGM)
6. **Verification Gate** — `bloxills-audit` (50+ rule static scan + Spec-Match Scorecard)

### Where the Code Lives

<!-- /setup-bloxills sets ONE of the two modes below based on project setup: -->
- **Mode A (Rojo / Argon Local Repo)**: Luau source lives under `src/` synced to Studio via `default.project.json`, audited with `python scripts/bloxills_audit.py src/`.
- **Mode B (Roblox Studio Cloud / MCP)**: Luau scripts and instances live in Roblox Studio and are edited via Studio MCP (`execute_luau`, `multi_edit`). Local folder holds planning docs (`ROADMAP.md`, `docs/GDD-SPEC.md`).

### Project Docs

- **Spec / GDD:** `docs/GDD-SPEC.md`
- **Roadmap:** `ROADMAP.md` (`[ ]` pending · `[~]` built & audited · `[x]` playtested & done)
