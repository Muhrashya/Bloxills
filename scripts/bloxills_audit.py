#!/usr/bin/env python3
"""Bloxills Static Security, Quality, Economy & Spec-Match Auditor for Roblox Projects.

Scans `.luau`, `.lua`, `.rbxlx` (XML place files), and `default.project.json`
across 30+ high-signal Roblox rules and optional `GDD-SPEC.md` acceptance criteria.

Usage:
    python scripts/bloxills_audit.py <project_path>
    python scripts/bloxills_audit.py <project_path> --spec docs/GDD-SPEC.md --format markdown
    python scripts/bloxills_audit.py <project_path> --format json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

SKIP_DIRS = {
    ".git",
    "node_modules",
    "Packages",
    "ServerPackages",
    "DevPackages",
    "_Index",
    ".wally",
    ".pesde",
    "__pycache__",
}

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


@dataclass
class Finding:
    rule_id: str
    severity: str  # CRITICAL | HIGH | MEDIUM | LOW
    domain: str
    file: str
    line: int
    title: str
    snippet: str
    fix: str


@dataclass
class SourceUnit:
    label: str
    content: str
    is_client_hint: bool
    is_server_hint: bool


def classify_script_side(path_str: str) -> tuple[bool, bool]:
    low = path_str.lower().replace("\\", "/")
    is_client = any(
        tok in low
        for tok in (
            ".client.",
            "/client/",
            "localscript",
            "starterplayer",
            "startergui",
            "starterpack",
            "replicatedfirst",
        )
    )
    is_server = any(
        tok in low
        for tok in (".server.", "/server/", "serverscriptservice", "serverstorage")
    )
    return is_client, is_server


def load_sources(target: Path) -> list[SourceUnit]:
    units: list[SourceUnit] = []
    files: Iterable[Path] = [target] if target.is_file() else target.rglob("*")

    for p in files:
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if not p.is_file():
            continue

        suffix = p.suffix.lower()
        rel = str(p.relative_to(target) if target.is_dir() else p.name)

        if suffix in {".luau", ".lua"}:
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            c_hint, s_hint = classify_script_side(rel)
            units.append(SourceUnit(rel, text, c_hint, s_hint))

        elif suffix == ".rbxlx":
            try:
                tree = ET.parse(p)
                root = tree.getroot()
                for item in root.iter("Item"):
                    cls = item.attrib.get("class", "")
                    if cls not in {"Script", "LocalScript", "ModuleScript"}:
                        continue
                    props = item.find("Properties")
                    if props is None:
                        continue
                    name = cls
                    source = ""
                    for child in props:
                        if child.attrib.get("name") == "Name" and child.text:
                            name = child.text
                        elif child.attrib.get("name") == "Source" and child.text:
                            source = child.text
                    if source.strip():
                        label = f"{rel}::{cls}:{name}"
                        units.append(
                            SourceUnit(
                                label,
                                source,
                                is_client_hint=(cls == "LocalScript"),
                                is_server_hint=(cls == "Script"),
                            )
                        )
            except ET.ParseError:
                continue

    return units


def strip_luau_comment(line: str) -> str:
    idx = line.find("--")
    if idx == -1:
        return line
    return line[:idx]


# Line-level regex rules: (rule_id, severity, domain, pattern, title, fix, side_filter)
# side_filter: None | "client" | "server"
LINE_RULES: list[tuple[str, str, str, str, str, str, str | None]] = [
    (
        "SEC-001",
        "CRITICAL",
        "Security",
        r"\brequire\s*\(\s*\d{5,}\s*\)",
        "Numeric asset require() detected (potential backdoor/malware)",
        "Remove numeric asset require() immediately or audit the asset ID and vendor clean source into your repo.",
        None,
    ),
    (
        "SEC-002",
        "CRITICAL",
        "Security",
        r"\bloadstring\s*\(",
        "Dynamic loadstring() execution detected",
        "Eliminate loadstring() in production scripts and disable ServerScriptService.LoadStringEnabled.",
        None,
    ),
    (
        "SEC-003",
        "CRITICAL",
        "Security",
        r"\b(getfenv|setfenv)\s*\(",
        "Environment manipulation (getfenv/setfenv) detected",
        "Remove getfenv/setfenv (deoptimizes Luau VM and is a common obfuscated backdoor vector).",
        None,
    ),
    (
        "SEC-004",
        "CRITICAL",
        "Security",
        r"discord(app)?\.com/api/webhooks/",
        "Hardcoded Discord webhook URL in script",
        "Never embed Discord webhooks directly in Roblox scripts (especially clients). Use a rate-limited server proxy with secret management.",
        None,
    ),
    (
        "SEC-005",
        "CRITICAL",
        "Security",
        r"\.OnServer(?:Event|Invoke)\s*[:=]\s*(?:Connect\s*\(\s*)?function\s*\(\s*\w+\s*,[^)]*\b(price|cost|damage|dmg|reward|amount|cash|coins|money|gems|isAdmin|admin)\b",
        "Remote handler appears to accept sensitive economy/combat/admin value from client",
        "Accept only intent IDs (e.g. itemId, skillId) from clients; look up price, damage, reward, and admin rank exclusively on the server.",
        None,
    ),
    (
        "SEC-006",
        "HIGH",
        "Security",
        r":InvokeClient\s*\(",
        "Server invokes RemoteFunction:InvokeClient() (yield-hang exploit risk)",
        "Replace InvokeClient() with a one-way RemoteEvent + server timeout; exploiters can hang InvokeClient forever.",
        None,
    ),
    (
        "SEC-008",
        "CRITICAL",
        "AssetSecurity",
        r"(game\s*:\s*GetObjects\s*\(|string\.reverse\s*\([^)]*(eriuqer|ptth|gnirtsdaol)|string\.char\s*\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+)",
        "Suspicious obfuscated string/loader pattern (Creator Store backdoor signature)",
        "Quarantine and audit the asset via bloxills-security; delete any obfuscated or hidden loader script immediately.",
        None,
    ),
    (
        "L10N-001",
        "LOW",
        "UI",
        r"\.Text\s*==\s*[\"'][A-Za-z ]{2,}[\"']",
        "Gameplay logic branches directly on displayed UI `.Text` string (breaks localization)",
        "Branch on stable IDs or Attributes (`button:GetAttribute('ActionId')`) so auto-translated UI never breaks gameplay.",
        None,
    ),
    (
        "ADM-001",
        "CRITICAL",
        "Admin",
        r"\b(isAdmin|IsAdmin|AdminMode)\s*=\s*true",
        "Hardcoded/client-side admin boolean flag detected",
        "Verify admin roles strictly server-side via game.CreatorId, explicit UserId allowlist, or Group rank on every privileged call.",
        "client",
    ),
    (
        "DB-001",
        "HIGH",
        "Database",
        r":SetAsync\s*\(",
        "Raw DataStore:SetAsync() overwrites without atomic conflict resolution",
        "Use ProfileStore (session-locked UpdateAsync) for player data, or UpdateAsync() to prevent overwrite race conditions and item dupes.",
        None,
    ),
    (
        "API-001",
        "MEDIUM",
        "Architecture",
        r"(?<![.\w:])wait\s*\(",
        "Deprecated global wait() used",
        "Replace wait() with task.wait() for deterministic 60 Hz resumption without throttling.",
        None,
    ),
    (
        "API-002",
        "MEDIUM",
        "Architecture",
        r"(?<![.\w:])(spawn|delay)\s*\(",
        "Deprecated global spawn()/delay() used",
        "Replace spawn()/delay() with task.spawn()/task.delay().",
        None,
    ),
    (
        "API-003",
        "MEDIUM",
        "Lighting",
        r"\.Technology\s*=\s*Enum\.Technology\.",
        "Deprecated Lighting.Technology property used",
        "Migrate to 2026 Unified Lighting: Lighting.LightingStyle (Realistic/Soft) and Lighting.PrioritizeLightingQuality.",
        None,
    ),
    (
        "API-004",
        "MEDIUM",
        "Architecture",
        r"\b(Ray\.new|FindPartOnRay\w*)\s*\(",
        "Deprecated Ray.new / FindPartOnRay API used",
        "Use Workspace:Raycast(), Blockcast(), Spherecast(), or Shapecast() with RaycastParams.",
        None,
    ),
    (
        "API-005",
        "MEDIUM",
        "Animation",
        r"[Hh]umanoid\s*:\s*LoadAnimation\s*\(",
        "Deprecated Humanoid:LoadAnimation() used",
        "Load tracks via humanoid:FindFirstChildOfClass('Animator'):LoadAnimation(anim).",
        None,
    ),
    (
        "API-006",
        "MEDIUM",
        "Architecture",
        r"\bInstance\.new\s*\(\s*[\"'][A-Za-z0-9_]+[\"']\s*,",
        "Instance.new(className, parent) parent-in-constructor anti-pattern",
        "Create the instance, set all properties first, and assign .Parent last to avoid redundant property replication.",
        None,
    ),
    (
        "API-007",
        "LOW",
        "Architecture",
        r"Instance\.new\s*\(\s*[\"'](BodyVelocity|BodyGyro|BodyPosition|BodyForce|BodyThrust|BodyAngularVelocity|RocketPropulsion)[\"']",
        "Deprecated legacy BodyMover class instantiated",
        "Migrate to modern Mover Constraints: LinearVelocity, AlignOrientation, AlignPosition, VectorForce, AngularVelocity, LineForce.",
        None,
    ),
    (
        "API-008",
        "MEDIUM",
        "Physics",
        r"PhysicsService\s*:\s*(RegisterCollisionGroup|CreateCollisionGroup|SetPartCollisionGroup|CollisionGroupSetCollidable)\s*\(",
        "Superseded PhysicsService collision group API used",
        "Use workspace:RegisterCollisionGroup(), workspace:CollisionGroupSetCollidable(), and part.CollisionGroup = 'Name'.",
        None,
    ),
    (
        "API-009",
        "MEDIUM",
        "Objects",
        r":\s*(SetPrimaryPartCFrame|GetPrimaryPartCFrame|GetModelCFrame)\s*\(",
        "Deprecated Model PrimaryPart CFrame method used",
        "Use Model:PivotTo(cframe), Model:GetPivot(), or Model:GetBoundingBox().",
        None,
    ),
    (
        "API-010",
        "MEDIUM",
        "Physics",
        r"(?<!AssemblyLinear)(?<!AssemblyAngular)\.(Velocity|RotVelocity)\s*=",
        "Deprecated BasePart.Velocity / RotVelocity assignment",
        "Use BasePart.AssemblyLinearVelocity / AssemblyAngularVelocity or part:ApplyImpulse().",
        None,
    ),
    (
        "API-011",
        "MEDIUM",
        "Matchmaking",
        r"TeleportService\s*:\s*(Teleport|TeleportToPlaceInstance|TeleportToPrivateServer|TeleportPartyAsync|ReserveServer|ReserveServerAsync)\s*\(",
        "Deprecated TeleportService method used",
        "Use TeleportService:TeleportAsync(placeId, players, options) with options.ReservedServerId = HttpService:GenerateGUID(false).",
        None,
    ),
    (
        "API-012",
        "MEDIUM",
        "NPC-AI",
        r"PathfindingService\s*:\s*FindPathAsync\s*\(",
        "Superseded PathfindingService:FindPathAsync() used",
        "Reuse PathfindingService:CreatePath(params) + path:ComputeAsync(start, goal) + path.Blocked.",
        None,
    ),
    (
        "API-013",
        "MEDIUM",
        "UI",
        r"(\.Draggable\s*=\s*true|:\s*Tween(?:Position|Size|SizeAndPosition)\s*\()",
        "Deprecated GuiObject.Draggable or TweenPosition/TweenSize used",
        "Use UIDragDetector for drag-and-drop and TweenService:Create() / UiMotion for UI animations.",
        None,
    ),
    (
        "API-014",
        "MEDIUM",
        "Physics",
        r"\b(Region3\.new|FindPartsInRegion3\w*)\s*\(",
        "Deprecated Region3 spatial query used",
        "Use workspace:GetPartBoundsInBox(cframe, size, OverlapParams) or GetPartBoundsInRadius().",
        None,
    ),
    (
        "API-015",
        "MEDIUM",
        "Architecture",
        r":\s*Remove\s*\(\s*\)",
        "Deprecated Instance:Remove() used (leaks connections)",
        "Use Instance:Destroy() so signals and descendants are garbage-collected cleanly.",
        None,
    ),
    (
        "API-016",
        "MEDIUM",
        "Audio",
        r"\.AssetId\s*=",
        "Deprecated AudioPlayer.AssetId property used",
        "Use AudioPlayer.Asset (or modern *Content properties) instead of AssetId.",
        None,
    ),
    (
        "API-017",
        "MEDIUM",
        "Economy",
        r"(GamePassService\s*:\s*PlayerHasPass|AdService\s*:\s*ShowVideoAd)\s*\(",
        "Deprecated GamePassService / AdService method used",
        "Use MarketplaceService:GetPassOwnershipAsync() (or UserOwnsGamePassAsync) and AdService:ShowRewardedVideoAdAsync().",
        None,
    ),
    (
        "CHAT-001",
        "CRITICAL",
        "Chat",
        r"(game:GetService\s*\(\s*[\"']Chat[\"']\s*\)|:GetChatForUserAsync\s*\(|Chat:FilterStringForPlayerAsync)",
        "Removed/broken legacy Chat service or GetChatForUserAsync() detected",
        "Use TextChatService (TextChannel/TextChatCommand/TextChannelWindow) and TextService:FilterStringAsync() with GetNonChatStringForBroadcastAsync/ForUserAsync.",
        None,
    ),
    (
        "NET-001",
        "HIGH",
        "Matchmaking",
        r":GetJoinData\s*\(\s*\)\.TeleportData",
        "Direct TeleportData read — verify it is never trusted for currency, items, or permissions",
        "Clients can tamper with TeleportData; pass authoritative match configs via MemoryStore keyed by ReservedServerId.",
        "server",
    ),
    (
        "PERF-001",
        "HIGH",
        "Performance",
        r"while\s+true\s+do\b",
        "Unbounded `while true do` loop detected",
        "Prefer event-driven signals, RunService connections cleaned via Janitor/Trove, or explicit exit conditions (`while running do`).",
        None,
    ),
    (
        "PERF-002",
        "HIGH",
        "VFX",
        r"Instance\.new\s*\(\s*[\"']ParticleEmitter[\"']",
        "ParticleEmitter spawned in server script (replicates cosmetic VFX overhead)",
        "Send a lightweight event to nearby clients and spawn/pool ParticleEmitters strictly client-side.",
        "server",
    ),
    (
        "PERF-005",
        "MEDIUM",
        "Optimization",
        r"CollisionFidelity\s*=\s*Enum\.CollisionFidelity\.PreciseConvexDecomposition",
        "Expensive PreciseConvexDecomposition collision fidelity assigned",
        "Prefer CollisionFidelity.Box or Hull (or Tunable in Studio) for props/scenery to reduce physics CPU and RAM.",
        None,
    ),
    (
        "UI-001",
        "MEDIUM",
        "UI",
        r"TextScaled\s*=\s*true",
        "TextScaled enabled — verify UITextSizeConstraint is paired",
        "Pair TextScaled = true with a UITextSizeConstraint (MinTextSize/MaxTextSize) to prevent tiny unreadable or huge clipped text.",
        None,
    ),
    (
        "BUG-001",
        "LOW",
        "SpecMatch",
        r"\b(TODO|FIXME|HACK|XXX)\b",
        "Unresolved TODO/FIXME marker left in script",
        "Resolve or remove placeholder markers before declaring the build ship-ready.",
        None,
    ),
]


def audit_unit(unit: SourceUnit) -> list[Finding]:
    findings: list[Finding] = []
    lines = unit.content.splitlines()

    # File-level check: suspicious Toolbox malware script names
    low_label = unit.label.lower()
    if re.search(r"(^|[/\\:])(antilag|vaccine|infection|spread|rosync|backdoor)\b", low_label):
        findings.append(
            Finding(
                rule_id="SEC-009",
                severity="HIGH",
                domain="AssetSecurity",
                file=unit.label,
                line=1,
                title="Suspicious Toolbox/Creator Store script name detected",
                snippet=unit.label,
                fix="Inspect every line with bloxills-security; free-model malware frequently disguises itself as AntiLag/Vaccine/RoSync.",
            )
        )

    # File-level check: --!strict missing
    first_lines = "\n".join(lines[:5])
    if "--!strict" not in first_lines and len(lines) >= 15:
        findings.append(
            Finding(
                rule_id="ARCH-001",
                severity="LOW",
                domain="Architecture",
                file=unit.label,
                line=1,
                title="Missing `--!strict` Luau type-checking directive",
                snippet=lines[0][:100] if lines else "",
                fix="Add `--!strict` on line 1 to catch nil-index, type mismatch, and API typos before runtime.",
            )
        )

    # Check GetDescendants inside Heartbeat/RenderStepped/PreRender block (heuristic)
    if re.search(
        r"(Heartbeat|RenderStepped|PreRender|Stepped)\s*:\s*Connect[\s\S]{0,600}:GetDescendants\s*\(",
        unit.content,
    ):
        findings.append(
            Finding(
                rule_id="PERF-003",
                severity="HIGH",
                domain="Performance",
                file=unit.label,
                line=1,
                title="GetDescendants() called inside per-frame RunService loop",
                snippet="RunService -> :GetDescendants()",
                fix="Cache targets via CollectionService tags (`GetTagged` + `GetInstanceAddedSignal`) instead of scanning every frame.",
            )
        )

    # Check OnServerEvent without any typeof() or finite-number guard in the file
    if re.search(r"\.OnServer(?:Event|Invoke)", unit.content):
        if "typeof(" not in unit.content and "type(" not in unit.content:
            findings.append(
                Finding(
                    rule_id="SEC-007",
                    severity="HIGH",
                    domain="Security",
                    file=unit.label,
                    line=1,
                    title="Remote server handler file lacks runtime `typeof()` argument validation",
                    snippet=".OnServerEvent / .OnServerInvoke without typeof()",
                    fix="Validate every incoming Remote argument with `typeof()`, finite number checks (`v == v and math.abs(v) < math.huge`), and rate limiting.",
                )
            )

    # Check TweenService:Create inside RenderStepped/Heartbeat
    if re.search(
        r"(Heartbeat|RenderStepped|PreRender)\s*:\s*Connect[\s\S]{0,500}TweenService\s*:\s*Create\s*\(",
        unit.content,
    ):
        findings.append(
            Finding(
                rule_id="PERF-004",
                severity="HIGH",
                domain="UI",
                file=unit.label,
                line=1,
                title="TweenService:Create() called inside per-frame loop",
                snippet="RunService -> TweenService:Create()",
                fix="Use lerp / damped Spring math inside frame loops instead of allocating new Tween instances 60 times/sec.",
            )
        )

    # Check UI TextScaled file-level suppression if UITextSizeConstraint exists in same file
    has_text_constraint = "UITextSizeConstraint" in unit.content

    for idx, raw_line in enumerate(lines, 1):
        code_part = strip_luau_comment(raw_line)
        for rule_id, severity, domain, pattern, title, fix, side_filter in LINE_RULES:
            if side_filter == "client" and not unit.is_client_hint:
                continue
            if side_filter == "server" and not unit.is_server_hint:
                continue
            if rule_id == "UI-001" and has_text_constraint:
                continue
            target_text = raw_line if rule_id == "BUG-001" else code_part
            if re.search(pattern, target_text):
                findings.append(
                    Finding(
                        rule_id=rule_id,
                        severity=severity,
                        domain=domain,
                        file=unit.label,
                        line=idx,
                        title=title,
                        snippet=raw_line.strip()[:120],
                        fix=fix,
                    )
                )

    return findings


def audit_project_wide(units: list[SourceUnit]) -> list[Finding]:
    findings: list[Finding] = []
    combined = "\n".join(u.content for u in units)

    # 1. Multiple ProcessReceipt assignments
    receipt_hits: list[tuple[str, int]] = []
    for u in units:
        for idx, line in enumerate(u.content.splitlines(), 1):
            if re.search(r"ProcessReceipt\s*=", strip_luau_comment(line)):
                receipt_hits.append((u.label, idx))

    if len(receipt_hits) > 1:
        locs = ", ".join(f"{f}:{l}" for f, l in receipt_hits)
        findings.append(
            Finding(
                rule_id="ECON-001",
                severity="CRITICAL",
                domain="Economy",
                file=receipt_hits[0][0],
                line=receipt_hits[0][1],
                title=f"Multiple MarketplaceService.ProcessReceipt assignments ({len(receipt_hits)} found)",
                snippet=locs,
                fix="Consolidate into ONE global ProcessReceipt handler; multiple assignments silently overwrite earlier handlers and lose Robux purchases.",
            )
        )
    elif len(receipt_hits) == 1:
        f_label, f_line = receipt_hits[0]
        if "NotProcessedYet" not in combined or "PurchaseId" not in combined:
            findings.append(
                Finding(
                    rule_id="ECON-002",
                    severity="CRITICAL",
                    domain="Economy",
                    file=f_label,
                    line=f_line,
                    title="ProcessReceipt handler missing PurchaseId idempotency or NotProcessedYet fallback",
                    snippet="MarketplaceService.ProcessReceipt",
                    fix="Track processed receiptInfo.PurchaseId inside ProfileStore and return NotProcessedYet on load/grant errors.",
                )
            )

    # 2. Gacha / Egg / Crate / Spin without PolicyService compliance
    has_random_monetization = bool(
        re.search(r"(hatchEgg|openCrate|lootbox|spinWheel|paidRandom|gachaRoll|PromptProductPurchase)", combined, re.IGNORECASE)
        and re.search(r"(egg|crate|lootbox|gacha|spinwheel|rarity|odds)", combined, re.IGNORECASE)
    )
    if has_random_monetization and "ArePaidRandomItemsRestricted" not in combined:
        findings.append(
            Finding(
                rule_id="ECON-003",
                severity="CRITICAL",
                domain="Economy",
                file="<project-wide>",
                line=0,
                title="Random reward / gacha system detected without PolicyService compliance check",
                snippet="Missing PolicyService:GetPolicyInfoForPlayerAsync -> ArePaidRandomItemsRestricted",
                fix="Check policy.ArePaidRandomItemsRestricted server-side and client-side with a compliant deterministic fallback.",
            )
        )

    # 3. DataStoreService without ProfileStore/ProfileService or BindToClose
    if "DataStoreService" in combined and not re.search(r"\b(ProfileStore|ProfileService)\b", combined):
        if "BindToClose" not in combined:
            findings.append(
                Finding(
                    rule_id="DB-002",
                    severity="HIGH",
                    domain="Database",
                    file="<project-wide>",
                    line=0,
                    title="Direct DataStoreService usage without ProfileStore or game:BindToClose()",
                    snippet="DataStoreService without BindToClose",
                    fix="Adopt MadStudio's ProfileStore for session locking and safe shutdown flushes, or add game:BindToClose() save flushing.",
                )
            )

    # 4. Admin kick/ban without Players:BanAsync or audit log
    if re.search(r"\b(banPlayer|AdminBan|banUser)\b", combined, re.IGNORECASE) and "BanAsync" not in combined:
        findings.append(
            Finding(
                rule_id="ADM-002",
                severity="MEDIUM",
                domain="Admin",
                file="<project-wide>",
                line=0,
                title="Custom ban logic detected without official Players:BanAsync() API",
                snippet="Custom ban without BanAsync",
                fix="Use Players:BanAsync() for universe-wide enforcement, alt-account detection, and native GetBanHistoryAsync() history.",
            )
        )

    return findings


def match_spec(spec_path: Path, units: list[SourceUnit]) -> list[dict[str, str]]:
    if not spec_path.exists():
        return []
    spec_text = spec_path.read_text(encoding="utf-8", errors="replace")
    corpus = "\n".join(f"{u.label}\n{u.content}" for u in units).lower()

    results: list[dict[str, str]] = []
    # Match AC-01 lines or markdown checkboxes
    for line in spec_text.splitlines():
        m = re.match(r"^\s*[-*]\s*(?:\[( |x|X)\]\s*)?`?(AC-\d+)`?\s*[:\-]\s*(.+)$", line)
        if not m:
            continue
        checked = (m.group(1) or "").lower() == "x"
        ac_id = m.group(2)
        desc = m.group(3).strip()
        # Heuristic keyword coverage against scanned scripts
        sig_words = [
            w
            for w in re.findall(r"[a-zA-Z_][a-zA-Z0-9_]{3,}", desc.lower())
            if w not in {"must", "should", "with", "that", "this", "from", "into", "when", "player", "game", "zero", "every"}
        ]
        hits = [w for w in sig_words if w in corpus]
        ratio = (len(hits) / len(sig_words)) if sig_words else 1.0
        if checked or ratio >= 0.45:
            status = "MATCHED (verify runtime)"
        elif hits:
            status = "PARTIAL"
        else:
            status = "MISSING"
        results.append(
            {
                "id": ac_id,
                "requirement": desc,
                "matched_signals": ", ".join(hits[:6]) or "none",
                "status": status,
            }
        )
    return results


def build_report(target: Path, spec_path: Path | None) -> dict:
    units = load_sources(target)
    findings: list[Finding] = []
    for u in units:
        findings.extend(audit_unit(u))
    findings.extend(audit_project_wide(units))
    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.domain, f.file, f.line))

    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    by_domain: dict[str, dict[str, int]] = {}
    for f in findings:
        counts[f.severity] += 1
        d = by_domain.setdefault(f.domain, {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0})
        d[f.severity] += 1

    spec_matches = match_spec(spec_path, units) if spec_path else []
    missing_spec = sum(1 for s in spec_matches if s["status"] == "MISSING")

    if counts["CRITICAL"] > 0 or missing_spec > 0:
        verdict = "BLOCKED"
    elif counts["HIGH"] > 0:
        verdict = "CONDITIONAL PASS"
    else:
        verdict = "SHIP READY"

    return {
        "target": str(target),
        "files_scanned": len(units),
        "verdict": verdict,
        "counts": counts,
        "domains": by_domain,
        "spec_matches": spec_matches,
        "findings": [asdict(f) for f in findings],
    }


def render_markdown(report: dict) -> str:
    c = report["counts"]
    out = [
        "## Bloxills Audit & Match Scorecard",
        "",
        f"**Target:** `{report['target']}`  ",
        f"**Scripts Scanned:** `{report['files_scanned']}`  ",
        f"**Verdict:** `{report['verdict']}` (Critical: {c['CRITICAL']}, High: {c['HIGH']}, Medium: {c['MEDIUM']}, Low: {c['LOW']})",
        "",
    ]

    if report["domains"]:
        out += [
            "### Domain Summary",
            "| Domain | Status | Critical | High | Medium | Low |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
        for dom, dc in sorted(report["domains"].items()):
            status = "FAIL" if dc["CRITICAL"] else ("WARN" if dc["HIGH"] else "PASS")
            out.append(f"| {dom} | {status} | {dc['CRITICAL']} | {dc['HIGH']} | {dc['MEDIUM']} | {dc['LOW']} |")
        out.append("")

    if report["spec_matches"]:
        out += [
            "### Spec-Match Matrix",
            "| ID | Requirement | Signals Found | Status |",
            "| :--- | :--- | :--- | :---: |",
        ]
        for sm in report["spec_matches"]:
            out.append(f"| {sm['id']} | {sm['requirement']} | `{sm['matched_signals']}` | **{sm['status']}** |")
        out.append("")

    if report["findings"]:
        out.append("### Findings")
        for i, f in enumerate(report["findings"], 1):
            loc = f"`{f['file']}:{f['line']}`" if f["line"] else f"`{f['file']}`"
            out.append(f"{i}. **[{f['severity']}] [{f['rule_id']}] {f['title']}** — {loc}")
            if f["snippet"]:
                out.append(f"   - Evidence: `{f['snippet']}`")
            out.append(f"   - Fix: {f['fix']}")
    else:
        out.append("### Findings\nNo static defects detected across scanned scripts. Pair with runtime Studio playtest & visual device checks before publishing.")

    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Bloxills static Roblox security, quality & spec-match auditor.")
    parser.add_argument("target", help="Path to Roblox project directory, Luau file, or .rbxlx place file")
    parser.add_argument("--spec", type=str, default=None, help="Optional path to GDD-SPEC.md with AC-XX checklist")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Error: target path does not exist: {target}", file=sys.stderr)
        return 1

    spec_path = Path(args.spec).resolve() if args.spec else None
    report = build_report(target, spec_path)

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(render_markdown(report))

    return 2 if report["verdict"] == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
