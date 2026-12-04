# /bloxills — Master Roblox Development Router

Route the user's Roblox request automatically through the **Bloxills** 29-skill suite:

1. Read `bloxills/SKILL.md` (located in `.cursor/skills/bloxills/SKILL.md`, `~/.cursor/skills/bloxills/SKILL.md`, `.agents/skills/bloxills/SKILL.md`, or `skills/bloxills/SKILL.md`).
2. Classify the request into Grill/Plan (`bloxills-grill`), Build/Craft (1–4 matched domain skills in dependency order), Debug/Secure (`bloxills-security` + affected domain), or Audit/Match (`bloxills-audit`).
3. Load ONLY the matched `bloxills-*/SKILL.md` files (progressive disclosure).
4. Enforce 2026 Roblox standards (`--!strict`, `task.*`, Unified `LightingStyle`, `ProfileStore`, `PolicyService`, idempotent `ProcessReceipt`, `Players:BanAsync`, zero client trust, mobile-first UI).
5. When finishing a build or running `/bloxills audit`, execute `scripts/bloxills_audit.py` (if available) and verify 100% spec match + 0 Critical findings.
