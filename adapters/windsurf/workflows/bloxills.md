---
description: Route any Roblox Studio or Luau development request through the Bloxills 29-skill suite
---

# /bloxills — Windsurf Cascade Workflow

1. Locate and read `bloxills/SKILL.md` (`.windsurf/skills/bloxills/SKILL.md`, `.agents/skills/bloxills/SKILL.md`, or `skills/bloxills/SKILL.md`).
2. Route the user's request automatically to the matching specialist skills in dependency order:
   - Ambiguous / planning / `grill` → `bloxills-grill`
   - Audit / check / verify / match → `bloxills-audit` (and run `scripts/bloxills_audit.py`)
   - Domain craft → load only matched skills among `bloxills-ui`, `bloxills-animation`, `bloxills-vfx`, `bloxills-maps`, `bloxills-sculpting`, `bloxills-textures`, `bloxills-lighting`, `bloxills-weather`, `bloxills-audio`, `bloxills-economy`, `bloxills-database`, `bloxills-security`, `bloxills-admin`, `bloxills-architecture`, `bloxills-community`.
3. Enforce 2026 Roblox platform standards and finish with a spec-match and security/performance sanity audit.
