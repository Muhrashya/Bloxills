# Bloxills — GitHub Copilot Roblox Instructions

When the user asks for `/bloxills <request>` or works on Roblox Studio / Luau files:
1. Follow `skills/bloxills/SKILL.md` (or `.agents/skills/bloxills/SKILL.md`) to route to the relevant `bloxills-*` specialist skills.
2. Start large or underspecified designs with `bloxills-grill` (frontier decision rounds with recommended defaults).
3. Enforce 2026 Roblox APIs (`--!strict`, `task.*`, Unified `LightingStyle`, `ProfileStore`, `PolicyService`, single idempotent `ProcessReceipt`, `Players:BanAsync`, `Animator:LoadAnimation`, `Shapecast`/`Raycast`, `AudioPlayer`/`Wire`, client-only VFX).
4. Validate every RemoteEvent/RemoteFunction server-side (`typeof`, finite `NaN`/`Inf` check, range, cooldown, mutex lock).
5. Run `bloxills-audit` (`scripts/bloxills_audit.py`) to verify security, performance, and 100% spec match.
