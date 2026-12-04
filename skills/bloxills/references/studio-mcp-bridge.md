# Roblox Studio MCP Bridge Guide

When connected to the **Roblox Studio MCP server**, Bloxills combines its deep game-craft skills with Roblox's official engine diagnostics and live Studio automation tools.

---

## 1. Pairing Bloxills with Official `rbx-*` Studio Skills

Always call `list_roblox_studios` and `list_roblox_skills` at session start when Studio MCP is active. Pair official Studio skills with Bloxills domain skills as follows:

| Bloxills Skill | Official Studio Skill(s) to Co-Load | Live Studio MCP Tools to Use |
| :--- | :--- | :--- |
| `bloxills-ui` | `rbx-device-simulator-lua`, `rbx-input-action-system` | `execute_luau`, `screen_capture` (verify phone/tablet/desktop safe zones) |
| `bloxills-animation` | `rbx-input-action-system` | `generate_animation`, `start_stop_play`, `video_capture` |
| `bloxills-maps` | `rbx-convert-to-streaming`, `rbx-scene-analysis` | `search_game_tree`, `inspect_instance`, `generate_scene`, `screen_capture` |
| `bloxills-sculpting` | `rbx-import-asset`, `rbx-scene-analysis` | `generate_mesh`, `segment_mesh`, `generate_procedural_model`, `auto_setup_avatar` |
| `bloxills-textures` | `rbx-scene-analysis` | **Run FIRST**: `generate_material`, `generate_texture`, `upload_image`, `screen_capture` (look-dev swatch) |
| `bloxills-lighting` | `rbx-scene-analysis`, `rbx-perf-profiling` | `execute_luau`, `screen_capture` (before/after grading shots) |
| `bloxills-vfx` | `rbx-perf-profiling` | `generate_texture` (smear/flipbook textures FIRST!), `execute_luau`, `video_capture` |
| `bloxills-sfx` | — | `search_asset` (Creator Store audio lookup), `execute_luau` (`AudioPlayer`/`Wire`/DSP) |
| `bloxills-economy` | `rbx-process-receipt-misuse`, `rbx-instrument-analytics`, `rbx-configs-experimentation`, `rbx-open-cloud-usage` | `open_cloud_invoke`, `script_grep`, `script_read` |
| `bloxills-database` | `rbx-permissions`, `rbx-unit-test` | `script_read`, `execute_luau`, `get_console_output` |
| `bloxills-security` | `rbx-process-receipt-misuse`, `rbx-debug`, `rbx-network-simulator` | `script_grep`, `script_search`, `start_stop_play`, `get_console_output` |
| `bloxills-architecture` | `rbx-perf-profiling`, `rbx-luau-heap-profiling`, `rbx-network-simulator`, `rbx-convert-to-streaming`, `rbx-unit-test`, `rbx-docs-search` | `execute_luau`, `script_search`, `http_get` |
| `bloxills-audit` | `rbx-scene-analysis`, `rbx-perf-profiling`, `rbx-luau-heap-profiling`, `rbx-process-receipt-misuse`, `rbx-device-simulator-lua` | `script_grep`, `search_game_tree`, `screen_capture`, `start_stop_play`, `get_console_output` |

---

## 2. Live Verification Loop in Studio

Never declare a Studio build "done" without closing the visual + runtime verification loop:

1. **Apply changes** via `multi_edit` (scripts) or `execute_luau` (instances, UI, lighting, terrain).
2. **Capture visual proof** with `screen_capture` (for UI, maps, lighting, VFX stills) or `video_capture` (for animations, VFX loops, combat feel).
3. **Run playtest** with `start_stop_play`, exercise flows (`user_keyboard_input`, `user_mouse_input`, `character_navigation`), and inspect `get_console_output` for zero runtime errors/warnings.
4. **Device check UI** across Phone (small portrait/landscape), Tablet, Console 10-foot view, and Desktop 1080p using `rbx-device-simulator-lua`.
5. **Save safely** via `save_place` only after console errors are resolved.

---

## 3. Syncing Bloxills Directly into Roblox Studio Assistant

Roblox Studio Assistant supports custom user skills via `create_skill` (rules: lowercase `[a-z0-9_-]`, cannot start with `rbx-`).
To register the Bloxills master router directly inside Roblox Studio Assistant, run:

```bash
python scripts/export_universal_prompt.py --format studio-json
```

Then invoke `create_skill` with `skill_name: "bloxills"` using the generated payload (see `adapters/roblox-studio/studio-mcp-sync.md`).
