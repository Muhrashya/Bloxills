---
name: setup-bloxills
description: >-
  One-time setup that wires the 29-skill Bloxills Roblox suite into a game
  project. Detects Rojo/Argon vs Studio Cloud MCP, asks 3 quick questions,
  injects the canonical `## Bloxills` routing block into CLAUDE.md/AGENTS.md/
  GEMINI.md in place, and optionally seeds a lightweight `ROADMAP.md`. Run
  `/setup-bloxills` once when starting a Roblox project.
disable-model-invocation: true
license: MIT
metadata:
  author: Bloxills
  version: "3.1.0"
  role: bootstrapper
---

# Setup Bloxills (`/setup-bloxills`)

Wire the **Bloxills** 29-skill Roblox suite into a specific Roblox game project so every AI agent (Claude, Antigravity, Cursor, Windsurf, Codex, DeepSeek, Copilot, or Studio MCP) knows **where Luau code lives, how to work in vertical slices, and how to route `/bloxills` requests**.

This is a **fast, practical setup** — explore first, ask 3 short questions with smart defaults, confirm, then write cleanly in place.

---

## What `/setup-bloxills` Writes

1. A **`## Bloxills`** routing block injected into the project's agent instruction file(s) (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or `.cursor/rules/bloxills.mdc`), seeded from [references/agent-block.md](./references/agent-block.md):
   - **Where Code Lives** (Rojo/Argon Git repo vs Roblox Studio Cloud MCP)
   - **Vertical Slices Rule** (one playtestable slice at a time — no broken giant builds)
   - **29-Skill Roblox Lifecycle Map** & **Late-2026 Engine Rules**
   - **Always End With `## Next`** convention
2. Lightweight **`docs/agents/tracker.md`** + optional starter **`ROADMAP.md`** so slice progress stays clear across sessions.

---

## Setup Process (4 Steps)

### Step 1: Explore First (Never Ask What You Can Read!)
Inspect the project directory before asking anything:
- `default.project.json`, `wally.toml`, `pesde.toml`, `src/` — Is Luau synced via Rojo/Argon, or does it live directly in Roblox Studio cloud?
- `git remote -v` — Is this a Git repository?
- `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/` — Which agent config files already exist? Is there already a `## Bloxills` block?
- `ROADMAP.md`, `docs/GDD-SPEC.md` — What planning docs already exist?
- If Studio MCP (`list_roblox_studios`) is available, check whether a live Studio place is connected.

### Step 2: Ask 3 Quick Questions (With Auto-Detected Defaults)
Show a 2-line summary of what you detected, then ask only the unresolved choices:

1. **Where does your Luau code live?**
   - **A (Auto-default if `default.project.json` / `src/` exists): Rojo / Argon Local Repo** — Luau lives in `src/`, synced to Studio, audited with `scripts/bloxills_audit.py`.
   - **B (Auto-default if no `src/` exists): Roblox Studio Cloud (MCP)** — Luau and instances live in Roblox Studio and are edited via Studio MCP (`execute_luau`, `multi_edit`); local folder holds planning docs (`ROADMAP.md`, `docs/GDD-SPEC.md`).
2. **How do you want to track vertical slices?**
   - **A (Recommended): Local `ROADMAP.md`** — simple markdown checklist (seed from [references/tracker-local.md](./references/tracker-local.md)).
   - **B: GitHub Issues** — tracked via `gh` CLI (seed from [references/tracker-github.md](./references/tracker-github.md)).
   - **C: None** — skip tracker files; inject only the `## Bloxills` routing block.
3. **Which AI instruction file(s) should get the `## Bloxills` block?**
   - Default to **`AGENTS.md` + `CLAUDE.md`** (works across Claude Code, Antigravity, Codex, Cursor, Windsurf, DeepSeek, Copilot).

### Step 3: Write Cleanly In Place
- **Update in place**: If a `## Bloxills` block already exists in `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`, replace ONLY that section — never duplicate or overwrite unrelated project docs!
- Inject the canonical block from [references/agent-block.md](./references/agent-block.md) tailored to Choice 1 (Rojo/Argon vs Studio Cloud MCP).
- If Choice 2 is A or B, write `docs/agents/tracker.md` (and starter `ROADMAP.md` if Local & absent).

### Step 4: Report & Suggest Next Step
Confirm the files updated and end with **`## Next`**:
- Starting a **new game or major system**? Run **`/bloxills grill <your idea>`** (`bloxills-grill`) to lock down mechanics, schema, and vertical slices into `docs/GDD-SPEC.md`.
- Working on an **existing Roblox game**? Run **`/bloxills audit <path>`** (`bloxills-audit`) for a security, deprecated-API, and performance check, or jump straight into building with **`/bloxills <feature>`**!
