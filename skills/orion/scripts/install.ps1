<#
.SYNOPSIS
    Idempotent installer for ORION skills and specialist agents (PowerShell 5.1+).

.DESCRIPTION
    Copies ORION skills and agents from the source root into either the global
    Claude Code directory ($HOME\.claude) or a project directory (<Project>\.claude).
    Creates a timestamped backup before overwriting existing targets.
    Never modifies settings.json or settings.local.json automatically.

    When ORION is already installed at the target, the installer checks GitHub for
    a newer release and asks whether to update. Answering "no" cancels the whole
    installation (exit code 2). In a non-interactive session no question is asked
    and the local source is installed, exactly as before.

.EXAMPLE
    .\install.ps1 -Scope global -DryRun
    .\install.ps1 -Scope project -TargetDir "C:\path\to\project"
    .\install.ps1 -Scope global -Update
    .\install.ps1 -Scope global -PackageRepo "owner/repo"
#>
[CmdletBinding()]
param(
    [ValidateSet("global", "project")]
    [string]$Scope = "global",

    [string]$TargetDir = "",

    [string]$SourceRoot = "",

    [string]$PackageRepo = "",

    [switch]$DryRun,

    [switch]$NoBackup,

    [switch]$Update,

    [switch]$NoUpdate
)

$ErrorActionPreference = "Stop"

if ($Update -and $NoUpdate) {
    throw "-Update and -NoUpdate are mutually exclusive."
}

$DefaultPackageRepo = "GTheotista/ORION-AI-Assistant"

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

# ---------------------------------------------------------------- helpers --

function Get-OrionVersion {
    param([string]$SkillMdPath)

    if (-not (Test-Path $SkillMdPath)) { return $null }
    $text = Get-Content -Path $SkillMdPath -Raw -Encoding UTF8
    $m = [regex]::Match($text, 'release\s+\*\*v([0-9]+(?:\.[0-9]+)*)\*\*')
    if ($m.Success) { return $m.Groups[1].Value }
    return $null
}

function Test-VersionGreater {
    param([string]$Left, [string]$Right)

    if (-not $Left -or -not $Right) { return $false }
    $l = [version]$Left
    $r = [version]$Right
    return ($l -gt $r)
}

function Get-PackageRepoSlug {
    param([string]$Root, [string]$Override)

    if ($Override) { return $Override }

    $git = Get-Command git -ErrorAction SilentlyContinue
    if ($git) {
        try {
            # The remote URL is parsed for owner/repo only and is never printed:
            # it may carry embedded credentials.
            $url = (& git -C $Root remote get-url origin 2>$null | Select-Object -First 1)
            if ($url -and ($url -match 'github\.com[:/](?<slug>[^/\s]+/[^/\s]+?)(?:\.git)?\s*$')) {
                return $Matches['slug']
            }
        } catch {
            # No remote available (e.g. an unpacked archive) - fall back below.
        }
    }
    return $DefaultPackageRepo
}

function Get-RemoteVersion {
    param([string]$RepoSlug)

    $url = "https://raw.githubusercontent.com/$RepoSlug/main/skills/orion/SKILL.md"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 30
        $text = [string]$response.Content
        $m = [regex]::Match($text, 'release\s+\*\*v([0-9]+(?:\.[0-9]+)*)\*\*')
        if ($m.Success) { return $m.Groups[1].Value }
        Write-Host "  [WARN] Versi remote tidak terbaca dari SKILL.md GitHub."
    } catch {
        Write-Host "  [WARN] Gagal menghubungi GitHub: $($_.Exception.Message)"
    }
    return $null
}

function Get-RemotePackage {
    param([string]$RepoSlug, [string]$WorkDir)

    # The GitHub source zip is used on purpose: it extracts with Expand-Archive
    # (PowerShell 5.1+), so the installer does not depend on an external tar
    # binary whose path handling differs between Windows and POSIX.
    $zip = Join-Path $WorkDir "orion-package.zip"
    $extract = Join-Path $WorkDir "orion-package"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Write-Host "  [WARN] Remote archive dari branch 'main' belum diverifikasi checksum/signature (audit AUD-03)."
        Write-Host "         Untuk keamanan supply-chain penuh, lebih disarankan memakai 'git pull --ff-only' atau release tag terverifikasi."
        Invoke-WebRequest -Uri "https://github.com/$RepoSlug/archive/refs/heads/main.zip" -OutFile $zip -UseBasicParsing -TimeoutSec 180
        New-Item -ItemType Directory -Force -Path $extract | Out-Null
        Expand-Archive -Path $zip -DestinationPath $extract -Force
        $root = Get-ChildItem -Path $extract -Directory | Select-Object -First 1
        if (-not $root) { throw "package root not found after extraction" }
        return $root.FullName
    } catch {
        Write-Host "  [WARN] Package GitHub gagal diunduh: $($_.Exception.Message)"
        return $null
    }
}

function Read-YesNo {
    param([string]$Question, [bool]$Default = $true)

    $hint = if ($Default) { "Y/n" } else { "y/N" }
    while ($true) {
        $answer = Read-Host "$Question [$hint]"
        if ([string]::IsNullOrWhiteSpace($answer)) { return $Default }
        if ($answer -match '^(?i)(y|ya|yes)$') { return $true }
        if ($answer -match '^(?i)(n|tidak|no)$') { return $false }
        Write-Host "  Mohon jawab 'y' atau 'n'."
    }
}

# ------------------------------------------------------------ update flow --

$InstalledSkillMd = Join-Path $DestSkills "orion\SKILL.md"
$InstalledVersion = $null
if (Test-Path $InstalledSkillMd) {
    $InstalledVersion = Get-OrionVersion $InstalledSkillMd
}
$SourceVersion = Get-OrionVersion (Join-Path $SrcSkills "orion\SKILL.md")

$interactive = -not [Console]::IsInputRedirected
$installFromRemote = $false
$remoteVersion = $null
$repoSlug = Get-PackageRepoSlug -Root $SourceRoot -Override $PackageRepo
$workDir = $null

if ($InstalledVersion) {
    Write-Host "  Existing : ORION v$InstalledVersion sudah terpasang di $DestSkills"

    if ($Update) {
        $installFromRemote = $true
        Write-Host "  [UPDATE] -Update dipakai: paket terbaru dari GitHub ($repoSlug)."
    } elseif ($NoUpdate) {
        Write-Host "  [SKIP] -NoUpdate dipakai: paket dari sumber lokal, tanpa pembaruan."
    } else {
        $remoteVersion = Get-RemoteVersion -RepoSlug $repoSlug
        if ($remoteVersion -and (Test-VersionGreater -Left $remoteVersion -Right $InstalledVersion)) {
            if ($interactive) {
                $question = "ORION v$InstalledVersion sudah terpasang. Update ke v$remoteVersion dari GitHub ($repoSlug)?"
                if (-not (Read-YesNo -Question $question -Default $true)) {
                    Write-Host "  Instalasi dibatalkan (update tidak dipilih). Exit code 2."
                    exit 2
                }
                $installFromRemote = $true
            } else {
                Write-Host "  [INFO] v$remoteVersion tersedia di GitHub. Mode non-interaktif: install dari sumber lokal."
                Write-Host "         Jalankan interaktif atau dengan -Update untuk menerapkan versi itu."
            }
        } elseif ($remoteVersion) {
            Write-Host "  [INFO] GitHub v$remoteVersion - tidak lebih baru dari v$InstalledVersion."
        } else {
            Write-Host "  [INFO] Versi GitHub tidak dapat dicek; install dari sumber lokal."
        }
    }
} elseif ($Update) {
    $installFromRemote = $true
    Write-Host "  [UPDATE] -Update dipakai: paket terbaru dari GitHub ($repoSlug)."
}

if ($installFromRemote) {
    $remoteVersion = Get-RemoteVersion -RepoSlug $repoSlug
    if ($DryRun) {
        Write-Host "  [DRY-RUN] Akan mengunduh paket GitHub v$remoteVersion dan instal dari sana."
    } else {
        $workDir = Join-Path ([System.IO.Path]::GetTempPath()) "orion-install-$Stamp"
        New-Item -ItemType Directory -Force -Path $workDir | Out-Null
        $pkgRoot = Get-RemotePackage -RepoSlug $repoSlug -WorkDir $workDir
        if ($pkgRoot) {
            $SourceRoot = $pkgRoot
            $SrcSkills = Join-Path $pkgRoot "skills"
            $SrcAgents = Join-Path $pkgRoot "agents"
            Write-Host "  [OK] Paket GitHub v$remoteVersion diunduh: $pkgRoot"
        } else {
            Write-Host "  [WARN] Fallback ke sumber lokal: $SourceRoot"
            $installFromRemote = $false
        }
    }
}

# --------------------------------------------------------------- install --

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
        if ($IsDir -and (Test-Path $Dst)) {
            $excludeNames = @(".git", "__pycache__", ".DS_Store", "Thumbs.db")
            $srcRelSet = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
            Get-ChildItem -Path $Src -Recurse -File -Force | ForEach-Object {
                $rel = $_.FullName.Substring($Src.Length).TrimStart('\', '/')
                $parts = $rel -split '[\\/]'
                if ($parts | Where-Object { $excludeNames -contains $_ }) { return }
                if ($_.Extension -in @(".pyc", ".log")) { return }
                [void]$srcRelSet.Add($rel)
            }
            Get-ChildItem -Path $Dst -Recurse -File -Force | ForEach-Object {
                $rel = $_.FullName.Substring($Dst.Length).TrimStart('\', '/')
                $parts = $rel -split '[\\/]'
                if ($parts | Where-Object { $excludeNames -contains $_ }) { return }
                if ($rel -match '\.(pyc|log)$') { return }
                if (-not $srcRelSet.Contains($rel)) {
                    Write-Host "  [PRUNE] $($_.FullName)"
                }
            }
        }
        return
    }

    if ((Test-Path $Dst) -and (-not $NoBackup)) {
        $BakPath = Join-Path $BackupDir $RelBackup
        $BakParent = Split-Path -Parent $BakPath
        New-Item -ItemType Directory -Force -Path $BakParent | Out-Null
        Copy-Item -Path $Dst -Destination $BakPath -Recurse -Force
    }

    if ($IsDir) {
        # SR-13j (scoped): mirror-then-prune ONLY inside this ORION-owned skill directory.
        # Third-party skills, ~/.claude/orion.json, and backups/ are never touched.
        $excludeNames = @(".git", "__pycache__", ".DS_Store", "Thumbs.db")
        $srcRelSet = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
        Get-ChildItem -Path $Src -Recurse -File -Force | ForEach-Object {
            $rel = $_.FullName.Substring($Src.Length).TrimStart('\', '/')
            $parts = $rel -split '[\\/]'
            if ($parts | Where-Object { $excludeNames -contains $_ }) { return }
            if ($_.Extension -in @(".pyc", ".log")) { return }
            [void]$srcRelSet.Add($rel)
        }
        $dstExisting = @()
        if (Test-Path $Dst) {
            $dstExisting = Get-ChildItem -Path $Dst -Recurse -File -Force | ForEach-Object {
                $_.FullName.Substring($Dst.Length).TrimStart('\', '/')
            }
        }

        New-Item -ItemType Directory -Force -Path $Dst | Out-Null
        Get-ChildItem -Path $Src -Force | Where-Object { $_.Name -ne ".git" -and $_.Name -ne "__pycache__" } | ForEach-Object {
            Copy-Item -Path $_.FullName -Destination $Dst -Recurse -Force
        }

        foreach ($rel in $dstExisting) {
            $parts = $rel -split '[\\/]'
            if ($parts | Where-Object { $excludeNames -contains $_ }) { continue }
            if ($rel -match '\.(pyc|log)$') { continue }
            if (-not $srcRelSet.Contains($rel)) {
                $stalePath = Join-Path $Dst $rel
                if (Test-Path $stalePath) {
                    Remove-Item -Path $stalePath -Force
                    Write-Host "  [PRUNED] $stalePath"
                }
            }
        }
        Get-ChildItem -Path $Dst -Recurse -Directory -Force | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
            if ((Get-ChildItem -Path $_.FullName -Force | Measure-Object).Count -eq 0) {
                Remove-Item -Path $_.FullName -Force
            }
        }
    } else {
        Copy-Item -Path $Src -Destination $Dst -Force
    }
}

try {
    foreach ($s in $SkillItems) {
        Copy-WithBackup -Src $s.FullName -Dst (Join-Path $DestSkills $s.Name) -RelBackup "skills\$($s.Name)" -IsDir $true
    }

    foreach ($a in $AgentItems) {
        Copy-WithBackup -Src $a.FullName -Dst (Join-Path $DestAgents $a.Name) -RelBackup "agents\$($a.Name)" -IsDir $false
    }
} catch {
    if (-not $DryRun -and -not $NoBackup -and (Test-Path $BackupDir)) {
        Write-Host "  [ROLLBACK] Copy gagal ($($_.Exception.Message)); memulihkan dari backup $BackupDir ..."
        $bakSkills = Join-Path $BackupDir "skills"
        if (Test-Path $bakSkills) {
            Get-ChildItem -Path $bakSkills -Directory | ForEach-Object {
                $targetSkill = Join-Path $DestSkills $_.Name
                New-Item -ItemType Directory -Force -Path $targetSkill | Out-Null
                Copy-Item -Path (Join-Path $_.FullName "*") -Destination $targetSkill -Recurse -Force
            }
        }
        $bakAgents = Join-Path $BackupDir "agents"
        if (Test-Path $bakAgents) {
            Get-ChildItem -Path $bakAgents -File | ForEach-Object {
                Copy-Item -Path $_.FullName -Destination (Join-Path $DestAgents $_.Name) -Force
            }
        }
        Write-Host "  [ROLLBACK] Pemulihan selesai."
    }
    throw
}

# -------------------------------------------------- user profile (name) ---

# Asked once, on first install only: the name ORION greets the user with.
# The profile lives outside skills/ and agents/ so a reinstall never overwrites it.
$ProfilePath = Join-Path $DestClaude "orion.json"
if (-not $DryRun -and -not (Test-Path $ProfilePath) -and $interactive) {
    Write-Host ""
    Write-Host "  Profil pengguna: nama yang dipakai untuk menyapa Anda."
    $userName = Read-Host "  Nama (kosongkan untuk 'Anda' saja)"
    if ($null -eq $userName) { $userName = "" }
    $profile = [ordered]@{ name = $userName.Trim() }
    $json = $profile | ConvertTo-Json -Depth 3
    [System.IO.File]::WriteAllText($ProfilePath, $json, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "  [OK] Tersimpan: $ProfilePath"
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

if ($workDir -and (Test-Path $workDir)) {
    Remove-Item -Path $workDir -Recurse -Force
}

# Explicit success exit: without it the caller would read whatever exit code a
# native command left behind (e.g. `git remote get-url`), which would be
# misread as a failed or declined installation.
exit 0
