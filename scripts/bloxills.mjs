#!/usr/bin/env node
/**
 * Bloxills Universal Multi-Agent CLI (v3.2 — 29 Skills, 30 AI Agents)
 *
 * Usage:
 *   node scripts/bloxills.mjs list
 *   node scripts/bloxills.mjs agents
 *   node scripts/bloxills.mjs route "/bloxills make a glossy jelly popup shop UI and optimize my map"
 *   node scripts/bloxills.mjs audit ./my-roblox-game --spec ./docs/GDD-SPEC.md
 *   node scripts/bloxills.mjs install --target core|all|<agent1,agent2> --scope project|global [--dest <dir>]
 *   node scripts/bloxills.mjs validate
 *   node scripts/bloxills.mjs export
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const MANIFEST = JSON.parse(fs.readFileSync(path.join(ROOT, "manifest.json"), "utf8"));

function loadAgentTable() {
  const tsv = fs.readFileSync(path.join(ROOT, "scripts", "agents.tsv"), "utf8");
  const agents = [];
  for (const raw of tsv.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const [id, aliasStr, projectDir, globalDir, tools] = line.split("\t");
    const aliases = aliasStr && aliasStr !== "-" ? aliasStr.split(",").map((a) => a.trim().toLowerCase()) : [];
    agents.push({ id: id.trim().toLowerCase(), aliases, projectDir: projectDir.trim(), globalDir: globalDir.trim(), tools: (tools || "").trim() });
  }
  return agents;
}

const AGENTS = loadAgentTable();
const CORE_IDS = ["antigravity", "claude", "codex", "cursor", "windsurf", "deepseek", "copilot", "agents"];

function expandPath(p, scope, base) {
  const home = os.homedir();
  if (scope === "global") {
    if (p.startsWith("~/")) return path.join(home, p.slice(2));
    return path.resolve(p);
  }
  return path.join(base, p);
}

function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, entry.name);
    const d = path.join(dst, entry.name);
    if (entry.isDirectory()) copyDir(s, d);
    else fs.copyFileSync(s, d);
  }
}

function copyFileSafe(src, dst) {
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  fs.copyFileSync(src, dst);
}

function runPython(scriptRel, extraArgs = []) {
  const scriptPath = path.join(ROOT, scriptRel);
  const py = process.platform === "win32" ? "python" : "python3";
  const res = spawnSync(py, [scriptPath, ...extraArgs], { stdio: "inherit" });
  if (res.error) {
    const fallback = spawnSync("python", [scriptPath, ...extraArgs], { stdio: "inherit" });
    process.exit(fallback.status ?? 1);
  }
  process.exit(res.status ?? 0);
}

function installSkillsToDir(skillsTargetDir) {
  const srcSkills = path.join(ROOT, "skills");
  for (const s of MANIFEST.skills) {
    copyDir(path.join(srcSkills, s.name), path.join(skillsTargetDir, s.name));
  }
}

function resolveAgent(token) {
  const t = token.trim().toLowerCase();
  return AGENTS.find((a) => a.id === t) || AGENTS.find((a) => a.aliases.includes(t)) || null;
}

function parseFlags(args) {
  const flags = { target: "core", scope: "project", dest: process.cwd() };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--target" && args[i + 1]) flags.target = args[++i];
    else if (a === "--scope" && args[i + 1]) flags.scope = args[++i];
    else if (a === "--dest" && args[i + 1]) flags.dest = path.resolve(args[++i]);
  }
  return flags;
}

function cmdInstall(args) {
  const { target, scope, dest } = parseFlags(args);
  const home = os.homedir();
  const base = scope === "global" ? home : dest;

  let chosen = [];
  if (target === "all") {
    chosen = AGENTS;
  } else if (target === "core") {
    chosen = CORE_IDS.map(resolveAgent).filter(Boolean);
  } else {
    for (const tok of target.split(",")) {
      const found = resolveAgent(tok);
      if (found) chosen.push(found);
      else console.warn(`  [WARN] Unknown agent target: ${tok} (run 'node scripts/bloxills.mjs agents' to list all)`);
    }
  }

  // Deduplicate by resolved skills directory
  const installedDirs = new Set();
  console.log(`Installing Bloxills v${MANIFEST.version} (${MANIFEST.skills.length} skills) -> scope=${scope}, base=${base}`);

  for (const ag of chosen) {
    const skillsDir = expandPath(scope === "global" ? ag.globalDir : ag.projectDir, scope, base);
    if (!installedDirs.has(skillsDir)) {
      installSkillsToDir(skillsDir);
      installedDirs.add(skillsDir);
    }

    // Install agent-specific slash commands & routing rules
    if (ag.id === "claude") {
      copyFileSafe(path.join(ROOT, "adapters", "claude", "commands", "bloxills.md"), path.join(base, ".claude", "commands", "bloxills.md"));
      copyFileSafe(path.join(ROOT, "adapters", "claude", "commands", "setup-bloxills.md"), path.join(base, ".claude", "commands", "setup-bloxills.md"));
      if (scope === "project") copyFileSafe(path.join(ROOT, "CLAUDE.md"), path.join(base, "CLAUDE.md"));
    } else if (ag.id === "cursor") {
      copyFileSafe(path.join(ROOT, "adapters", "cursor", "commands", "bloxills.md"), path.join(base, ".cursor", "commands", "bloxills.md"));
      copyFileSafe(path.join(ROOT, "adapters", "cursor", "commands", "setup-bloxills.md"), path.join(base, ".cursor", "commands", "setup-bloxills.md"));
      if (scope === "project") {
        copyFileSafe(path.join(ROOT, "adapters", "cursor", "rules", "bloxills.mdc"), path.join(base, ".cursor", "rules", "bloxills.mdc"));
      }
    } else if (ag.id === "windsurf" && scope === "project") {
      copyFileSafe(path.join(ROOT, "adapters", "windsurf", "workflows", "bloxills.md"), path.join(base, ".windsurf", "workflows", "bloxills.md"));
      copyFileSafe(path.join(ROOT, "adapters", "windsurf", "workflows", "setup-bloxills.md"), path.join(base, ".windsurf", "workflows", "setup-bloxills.md"));
      copyFileSafe(path.join(ROOT, "adapters", "windsurf", "rules", "bloxills.md"), path.join(base, ".windsurf", "rules", "bloxills.md"));
    } else if (ag.id === "antigravity" && scope === "project") {
      copyFileSafe(path.join(ROOT, "AGENTS.md"), path.join(base, "AGENTS.md"));
      copyFileSafe(path.join(ROOT, "GEMINI.md"), path.join(base, "GEMINI.md"));
    } else if ((ag.id === "agents" || ag.id === "codex" || ag.id === "deepseek") && scope === "project") {
      copyFileSafe(path.join(ROOT, "AGENTS.md"), path.join(base, "AGENTS.md"));
      copyFileSafe(path.join(ROOT, "adapters", "cline", "bloxills.md"), path.join(base, ".clinerules", "bloxills.md"));
    } else if (ag.id === "copilot" && scope === "project") {
      copyFileSafe(path.join(ROOT, "adapters", "copilot", "copilot-instructions.md"), path.join(base, ".github", "copilot-instructions.md"));
    }

    console.log(`  [OK] ${ag.id.padEnd(13)} -> ${skillsDir}`);
  }

  console.log(`\nDone! First run '/setup-bloxills' in your Roblox game project, then invoke '/bloxills <request>'.`);
}

function cmdList() {
  console.log(`Bloxills v${MANIFEST.version} — ${MANIFEST.skills.length} Roblox Skills:\n`);
  for (const s of MANIFEST.skills) {
    console.log(`  [${String(s.phase).padStart(2, "0")}] ${s.name.padEnd(24)} (${s.role.padEnd(8)}) aliases: ${(s.aliases || []).join(", ")}`);
  }
}

function cmdAgents() {
  console.log(`Bloxills supports ${AGENTS.length} agent directories (via scripts/agents.tsv):\n`);
  for (const a of AGENTS) {
    console.log(`  ${a.id.padEnd(13)} project=${a.projectDir.padEnd(24)} global=${a.globalDir.padEnd(30)} (${a.tools})`);
  }
}

const [cmd, ...rest] = process.argv.slice(2);
switch (cmd) {
  case "list":
    cmdList();
    break;
  case "agents":
    cmdAgents();
    break;
  case "route":
    runPython("scripts/bloxills_route.py", rest);
    break;
  case "audit":
    runPython("scripts/bloxills_audit.py", rest);
    break;
  case "validate":
    runPython("scripts/validate_skills.py", rest);
    break;
  case "export":
    runPython("scripts/export_universal_prompt.py", rest.length ? rest : ["--format", "all"]);
    break;
  case "install":
    cmdInstall(rest);
    break;
  default:
    console.log(`Bloxills CLI v${MANIFEST.version} (${MANIFEST.skills.length} skills, ${AGENTS.length} agents)

Commands:
  list                                            List all ${MANIFEST.skills.length} Roblox skills
  agents                                          List all ${AGENTS.length} supported AI coding agents
  route "<prompt>" [--json]                       Test automatic /bloxills routing
  audit <path> [--spec GDD.md] [--format json]    Run 50+ rule static security, API & spec-match audit
  install [--target core|all|<ids>] [--scope project|global] [--dest <dir>]
  validate                                        Validate all SKILL.md files, plugin manifests & adapters
  export [--format all|universal|studio-json]     Build ChatGPT/DeepSeek prompt & Studio MCP payload`);
    break;
}
