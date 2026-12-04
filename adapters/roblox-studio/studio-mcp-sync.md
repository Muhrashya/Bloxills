# Syncing Bloxills into Roblox Studio Assistant (MCP `create_skill`)

Roblox Studio's built-in Assistant supports custom user skills saved directly to your Roblox account (accessible via Assistant Settings → Skills, or created programmatically through the Roblox Studio MCP `create_skill` tool).

> **Naming Rule:** Custom Studio skill names must match `[a-z0-9_-]` and **cannot** start with `rbx-` (reserved for Roblox's built-in skills). All `bloxills` / `bloxills-*` names comply 100%.

---

## Step 1: Generate the Studio Skill Payload

Run the exporter from the Bloxills root directory:

```bash
python scripts/export_universal_prompt.py --format studio-json
```

This generates `adapters/roblox-studio/studio-skill-payload.json` containing:
- A compact master `bloxills` skill entry (optimized for Studio Assistant's skill size), AND
- Individual entries for all 17 specialist skills (`bloxills-grill`, `bloxills-ui`, `bloxills-animation`, `bloxills-vfx`, `bloxills-maps`, `bloxills-sculpting`, `bloxills-textures`, `bloxills-lighting`, `bloxills-weather`, `bloxills-audio`, `bloxills-economy`, `bloxills-database`, `bloxills-security`, `bloxills-admin`, `bloxills-architecture`, `bloxills-community`, `bloxills-audit`).

## Step 2: Publish via Studio MCP

With Roblox Studio open and connected via MCP:
1. Call `list_roblox_studios` to get your `studio_id`.
2. Call `create_skill` with `studio_id`, `skill_name`, `skill_description`, and `skill_body` from `studio-skill-payload.json` (start with `bloxills` master router, plus any specialist skills you use most often inside Studio).
3. Inside Roblox Studio Assistant chat, type `/bloxills <your request>` — Studio Assistant will combine Bloxills with Roblox's built-in `rbx-*` diagnostic skills!
