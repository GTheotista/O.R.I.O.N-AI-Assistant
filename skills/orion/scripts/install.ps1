<#
.SYNOPSIS
    Idempotent installer for ORION skills and specialist agents (PowerShell 5.1+).

.DESCRIPTION
    Copies ORION skills and agents from the source root into either the global
    Claude Code directory ($HOME\.claude) or a project directory (<Project>\.claude).
    Creates a timestamped backup before overwriting existing targets.
    Never modifies settings.json or settings.local.json automatically.

.EXAMPLE
    .\install.ps1 -Scope global -DryRun
    .\install.ps1 -Scope project -TargetDir "C:\path\to\project"
#>
[CmdletBinding()]
param(
    [ValidateSet("global", "project")]
    [string]$Scope = "global",

    [string]$TargetDir = "",

    [string]$SourceRoot = "",

    [switch]$DryRun,

    [switch]$NoBackup
)

$ErrorActionPreference = "Stop"

if (-not $SourceRoot) {
    # scripts/install.ps1 -> skills/orion -> skills -> <orion-root>
    $SourceRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..")).Path
}

$SrcSkills = Join-Path $SourceRoot "skills"
$SrcAgents = Join-Path $SourceRoot "agents"

if (-not (Test-Path $SrcSkills) -or -not (Test-Path $SrcAgents)) {
    throw "SourceRoot '$SourceRoot' must contain 'skills' and 'agents' directories."
}

if ($Scope -eq "global") {
    $DestClaude = Join-Path $HOME ".claude"
} else {
    if (-not $TargetDir) {
        throw "When -Scope project is used, -TargetDir is required."
    }
    $DestClaude = Join-Path $TargetDir ".claude"
}

$DestSkills = Join-Path $DestClaude "skills"
$DestAgents = Join-Path $DestClaude "agents"
$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupDir = Join-Path $DestClaude "backups\orion-install-$Stamp"

Write-Host "ORION Installer (PowerShell)"
Write-Host "  Source : $SourceRoot"
Write-Host "  Scope  : $Scope"
Write-Host "  Target : $DestClaude"
Write-Host "  DryRun : $DryRun"

$SkillItems = Get-ChildItem -Path $SrcSkills -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }
$AgentItems = Get-ChildItem -Path $SrcAgents -File -Filter "*.md"

Write-Host "  Found  : $($SkillItems.Count) skills, $($AgentItems.Count) agents"

if (-not $DryRun) {
    New-Item -ItemType Directory -Force -Path $DestSkills | Out-Null
    New-Item -ItemType Directory -Force -Path $DestAgents | Out-Null
}

function Copy-WithBackup {
    param([string]$Src, [string]$Dst, [string]$RelBackup, [bool]$IsDir)

    if ($DryRun) {
        $Action = if (Test-Path $Dst) { "UPDATE" } else { "INSTALL" }
        Write-Host "  [$Action] $Dst"
        return
    }

    if ((Test-Path $Dst) -and (-not $NoBackup)) {
        $BakPath = Join-Path $BackupDir $RelBackup
        $BakParent = Split-Path -Parent $BakPath
        New-Item -ItemType Directory -Force -Path $BakParent | Out-Null
        Copy-Item -Path $Dst -Destination $BakPath -Recurse -Force
    }

    if ($IsDir) {
        New-Item -ItemType Directory -Force -Path $Dst | Out-Null
        Get-ChildItem -Path $Src -Force | Where-Object { $_.Name -ne ".git" -and $_.Name -ne "__pycache__" } | ForEach-Object {
            Copy-Item -Path $_.FullName -Destination $Dst -Recurse -Force
        }
    } else {
        Copy-Item -Path $Src -Destination $Dst -Force
    }
}

foreach ($s in $SkillItems) {
    Copy-WithBackup -Src $s.FullName -Dst (Join-Path $DestSkills $s.Name) -RelBackup "skills\$($s.Name)" -IsDir $true
}

foreach ($a in $AgentItems) {
    Copy-WithBackup -Src $a.FullName -Dst (Join-Path $DestAgents $a.Name) -RelBackup "agents\$($a.Name)" -IsDir $false
}

Write-Host ""
if ($DryRun) {
    Write-Host "Dry run complete. No files were written."
} else {
    Write-Host "Install complete."
    if (-not $NoBackup -and (Test-Path $BackupDir)) {
        Write-Host "Backup saved at: $BackupDir"
    }
    Write-Host "Note: settings.json was NOT modified."
    Write-Host "To enable PreToolUse safety hooks, review:"
    Write-Host "  $(Join-Path $DestSkills 'orion\scripts\hooks\settings-hooks-example.json')"
    Write-Host "Verify installation:"
    Write-Host "  python `"$(Join-Path $DestSkills 'orion\scripts\orion-selfcheck.py')`""
}
