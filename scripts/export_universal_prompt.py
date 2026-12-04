#!/usr/bin/env python3
"""Compiles Bloxills into portable bundles for web LLMs (ChatGPT, DeepSeek,
Claude.ai, Gemini Web) and Roblox Studio Assistant MCP (`create_skill`).

Usage:
    python scripts/export_universal_prompt.py --format all
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "manifest.json"
UNIVERSAL_OUT = ROOT / "adapters" / "universal" / "bloxills-universal-prompt.md"
STUDIO_OUT = ROOT / "adapters" / "roblox-studio" / "studio-skill-payload.json"


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.DOTALL)
    if not m:
        return {}, text
    fm_block, body = m.group(1), m.group(2).strip()
    meta: dict[str, str] = {}
    key: str | None = None
    buf: list[str] = []
    for line in fm_block.splitlines():
        if re.match(r"^[a-zA-Z0-9_-]+:\s*", line):
            if key:
                meta[key] = " ".join(buf).strip()
            k, v = line.split(":", 1)
            key = k.strip()
            v = v.strip()
            buf = [] if v in {">-", "|", ">", "|-"} else [v.strip("\"'")]
        elif key and (line.startswith("  ") or line.startswith("\t")):
            buf.append(line.strip())
    if key:
        meta[key] = " ".join(buf).strip()
    return meta, body


def export_universal() -> Path:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    sections: list[str] = [
        "# Bloxills — Universal Roblox Master System Prompt",
        "",
        "> Paste this file into **ChatGPT (Custom GPT / Projects)**, **DeepSeek Chat**, **Claude.ai Projects**, **Gemini Gems**, or any OpenAI-compatible agent without native filesystem skill loading.",
        "> Trigger anytime by prefixing your message with **`/bloxills <request>`**.",
        "",
        "---",
        "",
    ]

    for entry in sorted(manifest["skills"], key=lambda s: (s["phase"], s["name"])):
        skill_path = ROOT / entry["path"] / "SKILL.md"
        meta, body = split_frontmatter(skill_path.read_text(encoding="utf-8"))
        sections.append(f"<!-- SKILL: {meta.get('name', entry['name'])} -->")
        sections.append(body)
        sections.append("\n---\n")

    UNIVERSAL_OUT.parent.mkdir(parents=True, exist_ok=True)
    UNIVERSAL_OUT.write_text("\n".join(sections), encoding="utf-8")
    return UNIVERSAL_OUT


def export_studio_json() -> Path:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    payload = []
    for entry in sorted(manifest["skills"], key=lambda s: (s["phase"], s["name"])):
        skill_path = ROOT / entry["path"] / "SKILL.md"
        meta, body = split_frontmatter(skill_path.read_text(encoding="utf-8"))
        payload.append(
            {
                "skill_name": meta.get("name", entry["name"]),
                "skill_description": meta.get("description", ""),
                "skill_body": body,
            }
        )

    STUDIO_OUT.parent.mkdir(parents=True, exist_ok=True)
    STUDIO_OUT.write_text(json.dumps({"skills": payload}, indent=2), encoding="utf-8")
    return STUDIO_OUT


def main() -> int:
    parser = argparse.ArgumentParser(description="Export Bloxills universal prompt and Studio MCP payloads.")
    parser.add_argument("--format", choices=["all", "universal", "studio-json"], default="all")
    args = parser.parse_args()

    if args.format in {"all", "universal"}:
        out = export_universal()
        print(f"Wrote universal prompt: {out} ({out.stat().st_size:,} bytes)")
    if args.format in {"all", "studio-json"}:
        out = export_studio_json()
        print(f"Wrote Roblox Studio MCP payload: {out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
