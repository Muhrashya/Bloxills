# Bloxills — Antigravity / Gemini Instructions (`GEMINI.md`)

All 29 Bloxills Roblox skills are registered via `.agents/skills.json` pointing to `skills/`.

- Run `/setup-bloxills` (`skills/setup-bloxills/SKILL.md`) once in any new Roblox game project so Rojo vs Studio Cloud MCP and project routing are configured.
- On `/bloxills <request>` or any Roblox development task, activate **`bloxills`** (`skills/bloxills/SKILL.md`), load only matching specialist skills in Texture-First dependency order (`bloxills-textures` FIRST for realistic worlds/objects/VFX), pair with Roblox Studio MCP (`list_roblox_skills` + official `rbx-*` skills) when connected, finish with **`bloxills-audit`** (`scripts/bloxills_audit.py`), and always end with a `## Next` recommendation.
