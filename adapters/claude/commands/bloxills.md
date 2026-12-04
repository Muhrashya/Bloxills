---
description: Route any Roblox Studio or Luau task across Bloxills' 29 skills (Texture-First PBR, smear/pro VFX, dedicated SFX/Foley, jelly UI, 3D objects, maps, combat, optimization, security & audit).
argument-hint: "[grill | audit | texture | lighting | map | object | optimize | ui | anim | vfx | sfx | audio | combat | quests | physics | npc | input | match | chat | economy | db | security | admin | arch | genre | request]"
---

Invoke the **Bloxills** master router skill (`bloxills/SKILL.md`) for:

`$ARGUMENTS`

Instructions:
1. Read the installed `bloxills/SKILL.md` router (check `.claude/skills/bloxills/SKILL.md`, `~/.claude/skills/bloxills/SKILL.md`, `.agents/skills/bloxills/SKILL.md`, or `skills/bloxills/SKILL.md`).
2. Classify the user's request (`$ARGUMENTS`) and load ONLY the matching `bloxills-*` specialist skills in Texture-First dependency order (`bloxills-textures` FIRST for realistic maps, 3D objects, or custom VFX).
3. If `$ARGUMENTS` is empty, broad, or starts with `grill`, launch `bloxills-grill` in Matt Pocock-style frontier rounds before editing any code.
4. If `$ARGUMENTS` starts with `audit` (or asks to check/match if everything is good), run `bloxills-audit` including `scripts/bloxills_audit.py` and deliver the Spec-Match Scorecard.
5. If Roblox Studio MCP is connected, co-load matching official `rbx-*` skills and visually verify changes.
