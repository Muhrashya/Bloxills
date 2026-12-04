# Bloxills — Cline / Roo Code / DeepSeek IDE Rule

When the user types `/bloxills <request>` or requests any Roblox Studio / Luau development task:

1. Read `skills/bloxills/SKILL.md` (or `.agents/skills/bloxills/SKILL.md`) first.
2. Route automatically to ONLY the matching specialist skills under `skills/bloxills-*/SKILL.md` (or run `python scripts/bloxills_route.py "<request>"`).
3. Use `bloxills-grill` before big builds; use `bloxills-audit` + `python scripts/bloxills_audit.py <path>` to verify security, performance, and spec match after builds.
4. Strictly enforce 2026 Roblox standards: zero client trust, `--!strict` Luau, `task.*`, Unified `LightingStyle`, `ProfileStore`, `PolicyService`, idempotent `ProcessReceipt`, `Players:BanAsync`, mobile-first UI, and client-side VFX/Audio.
