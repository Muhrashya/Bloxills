# Bloxills — Claude Code Instructions (`CLAUDE.md`)

This project uses the **Bloxills** 29-skill Roblox development suite (`skills/`).

- Run `/setup-bloxills` once inside any new Roblox game project to configure Rojo vs Studio Cloud MCP and inject the project-specific `## Bloxills` routing block.
- Whenever the user invokes `/bloxills <request>` or requests Roblox Studio / Luau work:
  1. Follow `skills/bloxills/SKILL.md` to route automatically to the right specialist skill(s).
  2. Enforce the **Texture-First visual pipeline**: run `bloxills-textures` BEFORE building realistic maps, 3D objects, or custom VFX (smear arcs, flipbooks, noise strips).
  3. Work in playable vertical slices (`bloxills-grill` → build → `bloxills-audit`) and always end with a `## Next` recommendation.
  4. When auditing or finishing multi-file builds, run `python scripts/bloxills_audit.py <path>` (or `node scripts/bloxills.mjs audit <path>`) and verify 100% spec match using `skills/bloxills-audit/SKILL.md`.
- See `AGENTS.md` and `manifest.json` for the complete 29-skill registry and execution order.
