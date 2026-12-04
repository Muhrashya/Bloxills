# Bloxills — Universal Roblox Agent Instructions (`AGENTS.md`)

When the user writes `/setup-bloxills`, `/bloxills <request>`, or asks for any **Roblox Studio / Luau / Roblox game development** task:

1. **First-Time Project Setup**: On `/setup-bloxills`, run `skills/setup-bloxills/SKILL.md` to configure Rojo/Argon vs Studio Cloud MCP, inject the `## Bloxills` block, and optionally seed `ROADMAP.md`.
2. **Load the Master Router**: Read `skills/bloxills/SKILL.md` first (29 pure Roblox skills).
3. **Route Automatically (Progressive Disclosure + Texture-First Visuals)**: Match the user's intent to the 1–6 relevant specialist skills inside `skills/*/SKILL.md` (or run `python scripts/bloxills_route.py "<request>"`). Never load unrelated skills.
   - Ambiguous/new game or concept pitch → start with `skills/bloxills-grill/SKILL.md` (scoring + Matt Pocock frontier grilling).
   - Realistic maps, 3D objects, or custom VFX → **ALWAYS run `skills/bloxills-textures/SKILL.md` FIRST** (author/register PBR `MaterialVariant`, `SurfaceAppearance`, and custom smear/flipbook VFX textures before geometry or particles!).
   - Smear effects, anime impact frames, afterimages, Glass refraction waves, craters, lightning → `skills/bloxills-vfx/SKILL.md` + `skills/bloxills-animation/SKILL.md`.
   - Sound effects, Foley, layered impacts, whooshes, material footsteps, DSP sculpting → `skills/bloxills-sfx/SKILL.md` (+ `skills/bloxills-audio/SKILL.md` for mixing buses & music).
   - Anti-exploit, bugs, or Creator Store / Toolbox free models → `skills/bloxills-security/SKILL.md`.
   - Making 3D objects/props → `skills/bloxills-textures/SKILL.md` → `skills/bloxills-objects/SKILL.md`.
   - Optimizing maps, FPS, memory, or draw calls → `skills/bloxills-optimization/SKILL.md`.
   - UI popup/fade/slide/jelly animations & responsive archetypes → `skills/bloxills-ui/SKILL.md`.
   - "Audit", "verify", "check if everything matches / is good" → run `skills/bloxills-audit/SKILL.md` and `python scripts/bloxills_audit.py <target_path>`.
4. **Always End With `## Next`**: Close every completed task by recommending the logical next `/bloxills` step (vertical slices, never giant blind builds).
5. **Bridge Studio MCP & Enforce Late-2026 Roblox Non-Negotiables**: Co-load official `rbx-*` skills when Studio MCP is active; enforce zero client trust, `--!strict` Luau, `task.*`, Texture-First PBR, Unified `LightingStyle`, WorldRoot `workspace:RegisterCollisionGroup`, `Model:PivotTo()`, `Enum.ModelLevelOfDetail.SLIM`, `TeleportAsync` + `ReservedServerId`, `TextChatService` + `TextService:FilterStringAsync`, `ProfileStore`, `PolicyService`, idempotent `ProcessReceipt`, `Players:BanAsync`, `UIDragDetector`, `UserInputService.PreferredInput`, client-only VFX/SFX/Audio, and mobile-first UI.
