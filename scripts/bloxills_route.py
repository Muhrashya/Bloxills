#!/usr/bin/env python3
"""Bloxills deterministic prompt-to-skill router and dependency resolver.

Usage:
    python scripts/bloxills_route.py "/bloxills make a glossy simulator shop UI with daily rewards and anti-exploit"
    python scripts/bloxills_route.py --json "/bloxills audit src/"
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "manifest.json"

BROAD_BUILD_PATTERNS = [
    r"\bmake a (new )?(full )?(roblox )?game\b",
    r"\bbuild a (new )?(full )?(roblox )?game\b",
    r"\bfrom scratch\b",
    r"\bstart a (new )?(project|game|experience)\b",
    r"\bplan (my|a|the) (game|system|feature)\b",
]

COMPOSITE_HINTS: list[tuple[str, list[str]]] = [
    # Keyword regex -> extra companion skills that prevent blind spots
    (r"\b(gacha|egg|hatch|crate|lootbox|spin wheel)\b", ["bloxills-economy", "bloxills-ui", "bloxills-vfx", "bloxills-sfx", "bloxills-security"]),
    (r"\b(trade|trading|auction)\b", ["bloxills-database", "bloxills-economy", "bloxills-security", "bloxills-ui"]),
    (r"\b(combat|sword|katana|rifle|gun|pistol|shotgun|battlegrounds|fighting|ability|skill moveset|parry|stunlock)\b", ["bloxills-combat", "bloxills-physics", "bloxills-textures", "bloxills-animation", "bloxills-vfx", "bloxills-sfx", "bloxills-security"]),
    (r"\b(smear|smear effect|impact frame|sakuga|afterimage|slash vfx|shockwave|refraction|crater|lightning arc|explosion vfx)\b", ["bloxills-textures", "bloxills-animation", "bloxills-vfx", "bloxills-sfx"]),
    (r"\b(realistic|photorealistic)\b", ["bloxills-textures", "bloxills-lighting"]),
    (r"\b(quest|quests|achievement|battlepass|daily rewards|index)\b", ["bloxills-quests", "bloxills-database", "bloxills-economy"]),
    (r"\b(admin|mod panel|moderation|ban)\b", ["bloxills-admin", "bloxills-security", "bloxills-database"]),
    (r"\b(shop|monetize|monetization|robux|gamepass|devproduct)\b|(?<!creator )\bstore\b(?! page)", ["bloxills-economy", "bloxills-ui", "bloxills-security"]),
    (r"\b(horror|scary)\b", ["bloxills-textures", "bloxills-lighting", "bloxills-maps", "bloxills-sfx", "bloxills-audio", "bloxills-community"]),
    (r"\b(optimize map|map optimization|laggy map|map lag|map fps)\b", ["bloxills-maps", "bloxills-optimization"]),
    (r"\b(make an object|build an object|build object|3d object|shop stall|training bench|destructible)\b", ["bloxills-textures", "bloxills-objects", "bloxills-optimization"]),
    (r"\b(jelly|popup|popout|fade in|fade out|slide in|slide out|squash and stretch|bouncy ui)\b", ["bloxills-ui", "bloxills-sfx"]),
    (r"\b(sfx|foley|sound effect|sound effects|whoosh|footstep|footsteps|hit sound)\b", ["bloxills-sfx", "bloxills-audio"]),
    (r"\b(vehicle|car|chassis|projectile|server authority)\b", ["bloxills-physics", "bloxills-input"]),
    (r"\b(boss|enemy|enemies|mob|mobs|pet follower|pathfinding|zombie)\b", ["bloxills-npc-ai", "bloxills-optimization"]),
    (r"\b(lobby|dungeon|matchmaking|reserved server|party queue)\b", ["bloxills-matchmaking", "bloxills-database"]),
    (r"\b(pet names?|sign texts?|custom chat|chat commands?|guild names?|clan names?)\b", ["bloxills-chat", "bloxills-security"]),
    (r"\b(creator store|toolbox|free model|free models|third-party asset|quarantine)\b", ["bloxills-security"]),
    (r"\b(localization|accessibility|colorblind)\b", ["bloxills-ui"]),
]


def load_manifest() -> dict[str, Any]:
    with MANIFEST_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def normalize_prompt(raw: str) -> str:
    text = raw.strip()
    if re.match(r"^/setup-bloxills\b", text, flags=re.IGNORECASE):
        return re.sub(r"^/setup-bloxills\b", "setup-bloxills", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"^/bloxills\b", "", text, flags=re.IGNORECASE).strip()
    # Strip CLI flags like --spec / --format so flag names don't false-trigger keywords
    text = re.sub(r"--[a-z0-9_-]+(?:\s+\S+)?", "", text, flags=re.IGNORECASE).strip()
    return text


def route_prompt(raw_prompt: str, max_skills: int = 6) -> dict[str, Any]:
    manifest = load_manifest()
    skills = manifest["skills"]
    by_name = {s["name"]: s for s in skills}

    cleaned = normalize_prompt(raw_prompt)
    lowered = cleaned.lower()

    if not cleaned:
        return {
            "prompt": raw_prompt,
            "mode": "grill",
            "explicit_subcommand": None,
            "routes": [by_name["bloxills"], by_name["bloxills-grill"]],
            "reason": "Empty /bloxills request — start with bloxills-grill to lock down intent before building.",
        }

    tokens = re.findall(r"[a-z0-9_-]+", lowered)
    first_token = tokens[0] if tokens else ""

    explicit_skill: str | None = None
    for s in skills:
        if first_token and first_token in [a.lower() for a in s.get("aliases", [])]:
            explicit_skill = s["name"]
            break

    scores: dict[str, float] = {}
    matched_terms: dict[str, list[str]] = {}

    if explicit_skill and explicit_skill != "bloxills":
        scores[explicit_skill] = 100.0
        matched_terms.setdefault(explicit_skill, []).append(f"subcommand:{first_token}")

    for s in skills:
        name = s["name"]
        if name == "bloxills":
            continue
        for kw in s.get("keywords", []):
            kw_l = kw.lower()
            # Avoid false-positive `bloxills-audit` trigger when user says "audit log(s)" for admin panels
            if name == "bloxills-audit" and kw_l == "audit" and re.search(r"\baudit logs?\b", lowered):
                # Only match if another standalone `audit` exists outside `audit log(s)`
                stripped = re.sub(r"\baudit logs?\b", "", lowered)
                if not re.search(r"\baudit\b", stripped):
                    continue
            # Avoid false-positive `bloxills-optimization` on "FPS shooter / FPS rifle / FPS game" (means First-Person Shooter, not frame rate!)
            if name == "bloxills-optimization" and kw_l == "fps" and re.search(r"\bfps\s+(game|shooter|rifle|gun|weapon|combat|pvp|map|hud|viewmodel|assault)\b", lowered):
                continue
            if " " in kw_l or "-" in kw_l:
                if kw_l in lowered:
                    scores[name] = scores.get(name, 0.0) + 4.5
                    matched_terms.setdefault(name, []).append(kw)
            else:
                if re.search(rf"\b{re.escape(kw_l)}\b", lowered):
                    scores[name] = scores.get(name, 0.0) + 3.0
                    matched_terms.setdefault(name, []).append(kw)

    # Apply composite companion hints only if user isn't doing a pure single-skill workflow subcommand
    if explicit_skill not in {"setup-bloxills", "bloxills-grill", "bloxills-audit"}:
        for pattern, companions in COMPOSITE_HINTS:
            if re.search(pattern, lowered):
                for comp in companions:
                    scores[comp] = scores.get(comp, 0.0) + 2.6
                    matched_terms.setdefault(comp, []).append("composite-hint")

    # Detect broad/underspecified greenfield requests -> recommend grilling first
    if any(re.search(pat, lowered) for pat in BROAD_BUILD_PATTERNS):
        scores["bloxills-grill"] = max(scores.get("bloxills-grill", 0.0), 8.0)
        matched_terms.setdefault("bloxills-grill", []).append("broad-build-guard")

    # Classify mode
    is_explicit_build = explicit_skill == "bloxills" and first_token == "build"
    has_debug_intent = bool(
        re.search(r"\b(bug|debug|fix|broken|crash|desync|memory leak|backdoor|hacked|duping|exploiter|lag|laggy|fps drop|oom)\b", lowered)
    )
    if explicit_skill == "setup-bloxills":
        mode = "setup"
    elif explicit_skill == "bloxills-audit" or (not is_explicit_build and scores.get("bloxills-audit", 0.0) >= 3.0):
        mode = "audit"
    elif explicit_skill == "bloxills-grill" or scores.get("bloxills-grill", 0.0) >= 6.0:
        mode = "grill"
    elif explicit_skill == "bloxills-optimization" or (not is_explicit_build and scores.get("bloxills-optimization", 0.0) >= 5.0 and re.search(r"\b(optimize|optimization|lag|fps|memory|oom|stutter)\b", lowered)):
        mode = "optimize"
    elif has_debug_intent and not is_explicit_build:
        mode = "debug"
    else:
        mode = "build"

    # Rank and select top skills (always keeping explicit match)
    ranked = sorted(scores.items(), key=lambda item: (-item[1], by_name[item[0]]["phase"]))
    selected_names = [name for name, score in ranked if score >= 2.5][:max_skills]

    if not selected_names:
        selected_names = ["bloxills-grill"]
        mode = "grill"

    # Order selected skills in strict architectural dependency phase order
    ordered_skills = sorted(
        [by_name[n] for n in selected_names],
        key=lambda s: s["phase"],
    )

    # For multi-skill builds, remind to close with audit verification
    post_verify = mode in {"build", "debug"} and "bloxills-audit" not in selected_names

    return {
        "prompt": raw_prompt,
        "mode": mode,
        "explicit_subcommand": first_token if explicit_skill else None,
        "routes": [
            {
                "name": s["name"],
                "path": s["path"] + "/SKILL.md",
                "phase": s["phase"],
                "role": s["role"],
                "score": round(scores.get(s["name"], 0.0), 2),
                "matched": sorted(set(matched_terms.get(s["name"], []))),
            }
            for s in ordered_skills
        ],
        "post_verify_with": "bloxills-audit" if post_verify else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Route a /bloxills prompt to specialist skills.")
    parser.add_argument("prompt", nargs="*", help="User request text")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    parser.add_argument("--max", type=int, default=6, help="Maximum specialist skills to route")
    args = parser.parse_args()

    raw = " ".join(args.prompt).strip()
    result = route_prompt(raw, max_skills=args.max)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Mode: {result['mode'].upper()}")
        if result["explicit_subcommand"]:
            print(f"Subcommand: {result['explicit_subcommand']}")
        print("Execution Order:")
        for idx, r in enumerate(result["routes"], 1):
            terms = ", ".join(r["matched"]) if r["matched"] else "default"
            print(f"  {idx}. {r['name']} ({r['path']})  [score={r['score']} | {terms}]")
        if result.get("post_verify_with"):
            print(f"Post-Build Gate: {result['post_verify_with']} (skills/bloxills-audit/SKILL.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
