#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="core"
SCOPE="project"
DEST="$(pwd)"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="$2"; shift 2 ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --dest) DEST="$2"; shift 2 ;;
    *) shift ;;
  esac
done

if command -v node >/dev/null 2>&1; then
  exec node "$ROOT/scripts/bloxills.mjs" install --target "$TARGET" --scope "$SCOPE" --dest "$DEST"
fi

BASE="$DEST"
if [[ "$SCOPE" == "global" ]]; then
  BASE="$HOME"
fi

copy_skills() {
  local dst="$1"
  mkdir -p "$dst"
  cp -R "$ROOT/skills/"* "$dst/"
}

IFS=',' read -ra TARGETS <<< "$( [[ "$TARGET" == "all" ]] && echo "antigravity,claude,codex,cursor,windsurf,cline,copilot" || echo "$TARGET" )"
for t in "${TARGETS[@]}"; do
  case "$t" in
    antigravity)
      d="$( [[ "$SCOPE" == "global" ]] && echo "$HOME/.gemini/config/skills" || echo "$BASE/.agents/skills" )"
      copy_skills "$d"
      [[ "$SCOPE" == "project" ]] && cp "$ROOT/AGENTS.md" "$BASE/AGENTS.md" && cp "$ROOT/GEMINI.md" "$BASE/GEMINI.md"
      echo "[OK] Antigravity -> $d"
      ;;
    claude)
      copy_skills "$BASE/.claude/skills"
      mkdir -p "$BASE/.claude/commands"
      cp "$ROOT/adapters/claude/commands/bloxills.md" "$BASE/.claude/commands/bloxills.md"
      cp "$ROOT/adapters/claude/commands/setup-bloxills.md" "$BASE/.claude/commands/setup-bloxills.md"
      [[ "$SCOPE" == "project" ]] && cp "$ROOT/CLAUDE.md" "$BASE/CLAUDE.md"
      echo "[OK] Claude Code -> $BASE/.claude/skills"
      ;;
    codex|chatgpt)
      copy_skills "$BASE/.codex/skills"
      [[ "$SCOPE" == "project" ]] && cp "$ROOT/AGENTS.md" "$BASE/AGENTS.md"
      echo "[OK] OpenAI Codex -> $BASE/.codex/skills"
      ;;
    cursor)
      copy_skills "$BASE/.cursor/skills"
      mkdir -p "$BASE/.cursor/commands"
      cp "$ROOT/adapters/cursor/commands/bloxills.md" "$BASE/.cursor/commands/bloxills.md"
      cp "$ROOT/adapters/cursor/commands/setup-bloxills.md" "$BASE/.cursor/commands/setup-bloxills.md"
      if [[ "$SCOPE" == "project" ]]; then
        mkdir -p "$BASE/.cursor/rules"
        cp "$ROOT/adapters/cursor/rules/bloxills.mdc" "$BASE/.cursor/rules/bloxills.mdc"
      fi
      echo "[OK] Cursor -> $BASE/.cursor/skills"
      ;;
    windsurf)
      d="$( [[ "$SCOPE" == "global" ]] && echo "$HOME/.codeium/windsurf/skills" || echo "$BASE/.windsurf/skills" )"
      copy_skills "$d"
      if [[ "$SCOPE" == "project" ]]; then
        mkdir -p "$BASE/.windsurf/workflows" "$BASE/.windsurf/rules"
        cp "$ROOT/adapters/windsurf/workflows/bloxills.md" "$BASE/.windsurf/workflows/bloxills.md"
        cp "$ROOT/adapters/windsurf/workflows/setup-bloxills.md" "$BASE/.windsurf/workflows/setup-bloxills.md"
        cp "$ROOT/adapters/windsurf/rules/bloxills.md" "$BASE/.windsurf/rules/bloxills.md"
      fi
      echo "[OK] Windsurf -> $d"
      ;;
    cline|deepseek|roo)
      copy_skills "$BASE/.agents/skills"
      if [[ "$SCOPE" == "project" ]]; then
        mkdir -p "$BASE/.clinerules"
        cp "$ROOT/adapters/cline/bloxills.md" "$BASE/.clinerules/bloxills.md"
      fi
      echo "[OK] Cline / Roo / DeepSeek -> $BASE/.agents/skills"
      ;;
    copilot)
      if [[ "$SCOPE" == "project" ]]; then
        mkdir -p "$BASE/.github"
        cp "$ROOT/adapters/copilot/copilot-instructions.md" "$BASE/.github/copilot-instructions.md"
        copy_skills "$BASE/.agents/skills"
        echo "[OK] GitHub Copilot -> .github/copilot-instructions.md"
      fi
      ;;
  esac
done

echo "Bloxills installed! Invoke '/bloxills <your Roblox request>' to route automatically."
