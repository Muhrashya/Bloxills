#!/usr/bin/env python3
"""Validates all Bloxills skills, frontmatter compliance, links, manifest, and adapters."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
MANIFEST_PATH = ROOT / "manifest.json"

REQUIRED_ADAPTERS = [
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".agents/skills.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "scripts/agents.tsv",
    "adapters/claude/commands/bloxills.md",
    "adapters/claude/commands/setup-bloxills.md",
    "adapters/cursor/commands/bloxills.md",
    "adapters/cursor/commands/setup-bloxills.md",
    "adapters/cursor/rules/bloxills.mdc",
    "adapters/windsurf/workflows/bloxills.md",
    "adapters/windsurf/workflows/setup-bloxills.md",
    "adapters/windsurf/rules/bloxills.md",
    "adapters/copilot/copilot-instructions.md",
    "adapters/cline/bloxills.md",
    "adapters/roblox-studio/studio-mcp-sync.md",
]


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not m:
        return {}
    block = m.group(1)
    data: dict[str, str] = {}
    current_key: str | None = None
    buf: list[str] = []
    for line in block.splitlines():
        if re.match(r"^[a-zA-Z0-9_-]+:\s*", line):
            if current_key:
                data[current_key] = " ".join(buf).strip()
            k, v = line.split(":", 1)
            current_key = k.strip()
            v = v.strip()
            if v in {">-", "|", ">", "|-"}:
                buf = []
            else:
                buf = [v.strip("\"'")]
        elif current_key and (line.startswith("  ") or line.startswith("\t")):
            buf.append(line.strip())
    if current_key:
        data[current_key] = " ".join(buf).strip()
    return data


def validate() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_names = {s["name"] for s in manifest["skills"]}

    disk_dirs = sorted([d for d in SKILLS_DIR.iterdir() if d.is_dir()])
    disk_names = {d.name for d in disk_dirs}

    if manifest_names != disk_names:
        missing_disk = manifest_names - disk_names
        missing_manifest = disk_names - manifest_names
        if missing_disk:
            errors.append(f"Skills in manifest.json missing on disk: {sorted(missing_disk)}")
        if missing_manifest:
            errors.append(f"Skills on disk missing in manifest.json: {sorted(missing_manifest)}")

    link_pattern = re.compile(r"\[[^\]]+\]\((\./[^)#]+)\)")

    for d in disk_dirs:
        skill_md = d / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"{d.name}: missing SKILL.md")
            continue

        text = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        name = fm.get("name", "")
        desc = fm.get("description", "")

        if not name:
            errors.append(f"{d.name}/SKILL.md: missing frontmatter `name`")
        elif name != d.name:
            errors.append(f"{d.name}/SKILL.md: frontmatter name `{name}` != directory `{d.name}`")
        if not re.match(r"^[a-z0-9][a-z0-9-]{0,63}$", name):
            errors.append(f"{d.name}/SKILL.md: invalid agentskills.io kebab-case name `{name}`")
        if name.startswith("rbx-"):
            errors.append(f"{d.name}/SKILL.md: name cannot start with reserved prefix `rbx-`")
        if not desc:
            errors.append(f"{d.name}/SKILL.md: missing frontmatter `description`")
        elif len(desc) > 1024:
            errors.append(f"{d.name}/SKILL.md: description exceeds 1024 chars ({len(desc)})")
        if "<" in desc or ">" in desc:
            errors.append(f"{d.name}/SKILL.md: frontmatter description contains `<` or `>` (rejected by claude.ai validator)")

        line_count = len(text.splitlines())
        if line_count > 300:
            warnings.append(f"{d.name}/SKILL.md is {line_count} lines (consider moving details into references/)")

        # Validate relative markdown links
        for match in link_pattern.finditer(text):
            rel_target = match.group(1)
            resolved = (d / rel_target).resolve()
            if not resolved.exists():
                errors.append(f"{d.name}/SKILL.md: broken link `{rel_target}`")

    for rel in REQUIRED_ADAPTERS:
        if not (ROOT / rel).exists():
            errors.append(f"Missing required adapter/config file: {rel}")

    # Claude.ai hosted plugin compatibility checks
    if (ROOT / "bin").exists():
        errors.append(
            "Top-level `bin/` directory exists (rejected by claude.ai-hosted plugin & marketplace validators; place scripts in `scripts/` instead)."
        )

    for manifest_rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        mp = ROOT / manifest_rel
        if mp.exists():
            try:
                data = json.loads(mp.read_text(encoding="utf-8"))
                if not re.match(r"^[a-z0-9][a-z0-9-]{0,63}$", str(data.get("name", ""))):
                    errors.append(f"{manifest_rel}: `name` must be lowercase kebab-case")
                if manifest_rel.endswith("plugin.json"):
                    for path_key in ("skills", "commands"):
                        val = data.get(path_key)
                        if isinstance(val, str):
                            if not val.startswith("./"):
                                errors.append(f"{manifest_rel}: `{path_key}` path must start with `./`")
                            elif not (ROOT / val).exists():
                                errors.append(f"{manifest_rel}: `{path_key}` path `{val}` does not exist")
                else:
                    for idx, plugin in enumerate(data.get("plugins", [])):
                        pname = str(plugin.get("name", ""))
                        if not re.match(r"^[a-z0-9][a-z0-9-]{0,63}$", pname):
                            errors.append(f"{manifest_rel}: plugins[{idx}].name `{pname}` must be kebab-case")
                        src = plugin.get("source")
                        if isinstance(src, str) and not (ROOT / src).exists():
                            errors.append(f"{manifest_rel}: plugins[{idx}].source `{src}` does not exist")
            except json.JSONDecodeError as exc:
                errors.append(f"{manifest_rel}: invalid JSON ({exc})")

    # Claude.ai command frontmatter checks (max 500-char description limit!)
    claude_cmds_dir = ROOT / "adapters" / "claude" / "commands"
    if claude_cmds_dir.exists():
        for cmd_md in sorted(claude_cmds_dir.glob("*.md")):
            cmd_fm = parse_frontmatter(cmd_md.read_text(encoding="utf-8"))
            cmd_desc = cmd_fm.get("description", "")
            if not cmd_desc:
                errors.append(f"{cmd_md.relative_to(ROOT)}: missing frontmatter `description`")
            elif len(cmd_desc) > 500:
                errors.append(
                    f"{cmd_md.relative_to(ROOT)}: command description exceeds Claude.ai 500-char limit ({len(cmd_desc)} chars)"
                )
            if "<" in cmd_desc or ">" in cmd_desc:
                errors.append(f"{cmd_md.relative_to(ROOT)}: command description contains `<` or `>`")

    print(f"Validated {len(disk_dirs)} skills and {len(REQUIRED_ADAPTERS)} adapter files.")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERROR] {e}")

    if errors:
        print(f"VALIDATION FAILED with {len(errors)} error(s).")
        return 1
    print("VALIDATION PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(validate())
