<#
.SYNOPSIS
    Installs the Bloxills 29-skill Roblox development suite across AI coding agents.
.EXAMPLE
    .\install.ps1 -Target all -Scope global
    .\install.ps1 -Target claude,cursor,antigravity -Scope project -Destination "C:\path\to\my-roblox-game"
#>
param(
    [string]$Target = "core",
    [ValidateSet("project", "global")]
    [string]$Scope = "project",
    [string]$Destination = (Get-Location).Path
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

if (Get-Command node -ErrorAction SilentlyContinue) {
    & node (Join-Path $Root "scripts\bloxills.mjs") install --target $Target --scope $Scope --dest $Destination
    exit $LASTEXITCODE
}

# Pure PowerShell fallback if Node is unavailable
$Base = if ($Scope -eq "global") { $HOME } else { (Resolve-Path $Destination).Path }
$AllTargets = @("antigravity", "claude", "codex", "cursor", "windsurf", "cline", "copilot")
$Selected = if ($Target -eq "all") { $AllTargets } else { $Target.Split(",") | ForEach-Object { $_.Trim().ToLower() } }

function Copy-SkillsTo([string]$DestSkills) {
    New-Item -ItemType Directory -Force -Path $DestSkills | Out-Null
    Get-ChildItem (Join-Path $Root "skills") -Directory | ForEach-Object {
        Copy-Item -Path $_.FullName -Destination (Join-Path $DestSkills $_.Name) -Recurse -Force
    }
}

foreach ($t in $Selected) {
    switch ($t) {
        "antigravity" {
            $d = if ($Scope -eq "global") { Join-Path $HOME ".gemini\config\skills" } else { Join-Path $Base ".agents\skills" }
            Copy-SkillsTo $d
            if ($Scope -eq "project") {
                Copy-Item (Join-Path $Root "AGENTS.md") (Join-Path $Base "AGENTS.md") -Force
                Copy-Item (Join-Path $Root "GEMINI.md") (Join-Path $Base "GEMINI.md") -Force
            }
            Write-Host "[OK] Antigravity -> $d"
        }
        "claude" {
            Copy-SkillsTo (Join-Path $Base ".claude\skills")
            New-Item -ItemType Directory -Force -Path (Join-Path $Base ".claude\commands") | Out-Null
            Copy-Item (Join-Path $Root "adapters\claude\commands\bloxills.md") (Join-Path $Base ".claude\commands\bloxills.md") -Force
            Copy-Item (Join-Path $Root "adapters\claude\commands\setup-bloxills.md") (Join-Path $Base ".claude\commands\setup-bloxills.md") -Force
            if ($Scope -eq "project") { Copy-Item (Join-Path $Root "CLAUDE.md") (Join-Path $Base "CLAUDE.md") -Force }
            Write-Host "[OK] Claude Code -> $(Join-Path $Base '.claude\skills')"
        }
        "codex" {
            Copy-SkillsTo (Join-Path $Base ".codex\skills")
            if ($Scope -eq "project") { Copy-Item (Join-Path $Root "AGENTS.md") (Join-Path $Base "AGENTS.md") -Force }
            Write-Host "[OK] OpenAI Codex -> $(Join-Path $Base '.codex\skills')"
        }
        "cursor" {
            Copy-SkillsTo (Join-Path $Base ".cursor\skills")
            New-Item -ItemType Directory -Force -Path (Join-Path $Base ".cursor\commands") | Out-Null
            Copy-Item (Join-Path $Root "adapters\cursor\commands\bloxills.md") (Join-Path $Base ".cursor\commands\bloxills.md") -Force
            Copy-Item (Join-Path $Root "adapters\cursor\commands\setup-bloxills.md") (Join-Path $Base ".cursor\commands\setup-bloxills.md") -Force
            if ($Scope -eq "project") {
                New-Item -ItemType Directory -Force -Path (Join-Path $Base ".cursor\rules") | Out-Null
                Copy-Item (Join-Path $Root "adapters\cursor\rules\bloxills.mdc") (Join-Path $Base ".cursor\rules\bloxills.mdc") -Force
            }
            Write-Host "[OK] Cursor -> $(Join-Path $Base '.cursor\skills')"
        }
        "windsurf" {
            $d = if ($Scope -eq "global") { Join-Path $HOME ".codeium\windsurf\skills" } else { Join-Path $Base ".windsurf\skills" }
            Copy-SkillsTo $d
            if ($Scope -eq "project") {
                New-Item -ItemType Directory -Force -Path (Join-Path $Base ".windsurf\workflows") | Out-Null
                New-Item -ItemType Directory -Force -Path (Join-Path $Base ".windsurf\rules") | Out-Null
                Copy-Item (Join-Path $Root "adapters\windsurf\workflows\bloxills.md") (Join-Path $Base ".windsurf\workflows\bloxills.md") -Force
                Copy-Item (Join-Path $Root "adapters\windsurf\workflows\setup-bloxills.md") (Join-Path $Base ".windsurf\workflows\setup-bloxills.md") -Force
                Copy-Item (Join-Path $Root "adapters\windsurf\rules\bloxills.md") (Join-Path $Base ".windsurf\rules\bloxills.md") -Force
            }
            Write-Host "[OK] Windsurf -> $d"
        }
        "cline" {
            Copy-SkillsTo (Join-Path $Base ".agents\skills")
            if ($Scope -eq "project") {
                New-Item -ItemType Directory -Force -Path (Join-Path $Base ".clinerules") | Out-Null
                Copy-Item (Join-Path $Root "adapters\cline\bloxills.md") (Join-Path $Base ".clinerules\bloxills.md") -Force
            }
            Write-Host "[OK] Cline / Roo / DeepSeek -> $(Join-Path $Base '.agents\skills')"
        }
        "copilot" {
            if ($Scope -eq "project") {
                New-Item -ItemType Directory -Force -Path (Join-Path $Base ".github") | Out-Null
                Copy-Item (Join-Path $Root "adapters\copilot\copilot-instructions.md") (Join-Path $Base ".github\copilot-instructions.md") -Force
                Copy-SkillsTo (Join-Path $Base ".agents\skills")
                Write-Host "[OK] GitHub Copilot -> .github\copilot-instructions.md"
            }
        }
    }
}
Write-Host "`nBloxills installed! Use '/bloxills <your Roblox request>' to route automatically."
