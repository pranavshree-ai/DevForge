<#
.SYNOPSIS
    DevForge Universal Skill Installer (Windows PowerShell 5.1+ compatible).
.DESCRIPTION
    Safely installs DevForge into Google Antigravity and/or Anthropic Claude Code.
    Backs up existing configurations, merges without removing existing tools or skills,
    supports DryRun, idempotency, profiles, and optional safety hooks.
#>
[CmdletBinding()]
param(
    [ValidateSet('antigravity', 'claude-code', 'both', 'auto')]
    [string]$Target = 'auto',

    [ValidateSet('core', 'design', 'testing', 'infra', 'full')]
    [string]$Profile = 'core',

    [switch]$DryRun,
    [switch]$NonInteractive,
    [switch]$SkipMcp,
    [switch]$IncludeHooks,

    # Optional override used for isolated automated testing
    [string]$HomeOverride = ''
)

$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir
$HomeDir = if ($HomeOverride -ne '') { $HomeOverride } else { $env:USERPROFILE }
$Timestamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$BackupRoot = Join-Path $HomeDir ".devforge\backups\$Timestamp"
$ManifestPath = Join-Path $HomeDir '.devforge\install-manifest.json'

$BeginMarker = '<!-- DEVFORGE:BEGIN -->'
$EndMarker = '<!-- DEVFORGE:END -->'

function Write-Info([string]$Msg) { Write-Host "[DevForge] $Msg" -ForegroundColor Cyan }
function Write-Ok([string]$Msg)   { Write-Host "[OK]       $Msg" -ForegroundColor Green }
function Write-WarnMsg([string]$Msg) { Write-Host "[WARN]     $Msg" -ForegroundColor Yellow }

function Backup-FileSafe([string]$FilePath) {
    if (-not (Test-Path $FilePath)) { return $null }
    $safeName = ($FilePath -replace '[:\\\/]', '_').TrimStart('_')
    $dest = Join-Path $BackupRoot $safeName
    if ($DryRun) {
        Write-Info "[DryRun] Would back up: $FilePath -> $dest"
        return $dest
    }
    New-Item -ItemType Directory -Force -Path $BackupRoot | Out-Null
    Copy-Item -Path $FilePath -Destination $dest -Force
    Write-Ok "Backed up: $FilePath -> $dest"
    return $dest
}

function Copy-SkillPayload([string]$DestSkillDir) {
    if ($DryRun) {
        Write-Info "[DryRun] Would sync DevForge skill files to: $DestSkillDir"
        return
    }
    New-Item -ItemType Directory -Force -Path $DestSkillDir | Out-Null
    Copy-Item -Path (Join-Path $RootDir 'SKILL.md') -Destination (Join-Path $DestSkillDir 'SKILL.md') -Force
    Copy-Item -Path (Join-Path $RootDir 'LICENSE') -Destination (Join-Path $DestSkillDir 'LICENSE') -Force
    Copy-Item -Path (Join-Path $RootDir 'README.md') -Destination (Join-Path $DestSkillDir 'README.md') -Force
    Copy-Item -Path (Join-Path $RootDir 'CHANGELOG.md') -Destination (Join-Path $DestSkillDir 'CHANGELOG.md') -Force

    foreach ($sub in @('references', 'scripts')) {
        $srcSub = Join-Path $RootDir $sub
        $dstSub = Join-Path $DestSkillDir $sub
        if (Test-Path $dstSub) {
            Remove-Item -Path $dstSub -Recurse -Force
        }
        Copy-Item -Path $srcSub -Destination $dstSub -Recurse -Force
    }
    Write-Ok "Installed unified skill payload at: $DestSkillDir"
}

function Get-ProfileServers([string]$ProfilesFile, [string]$SelectedProfile, [bool]$HasUvx) {
    $json = Get-Content -Path $ProfilesFile -Raw | ConvertFrom-Json
    $selected = [ordered]@{}
    $profileNames = switch ($SelectedProfile) {
        'core'    { @('core') }
        'design'  { @('core', 'design') }
        'testing' { @('core', 'testing') }
        'infra'   { @('core', 'infra') }
        'full'    { @('core', 'design', 'testing', 'infra') }
    }
    foreach ($p in $profileNames) {
        $pObj = $json.profiles.$p
        if ($null -ne $pObj -and $null -ne $pObj.mcpServers) {
            foreach ($prop in $pObj.mcpServers.PSObject.Properties) {
                $selected[$prop.Name] = $prop.Value
            }
        }
    }
    if ($SelectedProfile -eq 'full' -and $HasUvx) {
        $uvObj = $json.profiles.'optional-uv'
        if ($null -ne $uvObj -and $null -ne $uvObj.mcpServers) {
            foreach ($prop in $uvObj.mcpServers.PSObject.Properties) {
                $selected[$prop.Name] = $prop.Value
            }
        }
    }
    return $selected
}

function ConvertTo-HashtableDeep($Obj) {
    if ($null -eq $Obj) { return $null }
    if ($Obj -is [System.Management.Automation.PSCustomObject]) {
        $ht = [ordered]@{}
        foreach ($p in $Obj.PSObject.Properties) {
            $ht[$p.Name] = ConvertTo-HashtableDeep $p.Value
        }
        return $ht
    }
    if ($Obj -is [System.Collections.IList]) {
        $arr = New-Object System.Collections.ArrayList
        foreach ($item in $Obj) {
            [void]$arr.Add((ConvertTo-HashtableDeep $item))
        }
        return ,$arr
    }
    return $Obj
}

function Merge-MarkerBlock([string]$FilePath, [string]$SnippetPath) {
    $snippet = (Get-Content -Path $SnippetPath -Raw).Trim()
    $existing = ''
    if (Test-Path $FilePath) {
        $existing = Get-Content -Path $FilePath -Raw
    }

    $pattern = '(?s)' + [regex]::Escape($BeginMarker) + '.*?' + [regex]::Escape($EndMarker)
    if ($existing -match $pattern) {
        $updated = [regex]::Replace($existing, $pattern, $snippet)
    } elseif ($existing.Trim().Length -eq 0) {
        $updated = $snippet + "`r`n"
    } else {
        $updated = $existing.TrimEnd() + "`r`n`r`n" + $snippet + "`r`n"
    }

    if ($DryRun) {
        Write-Info "[DryRun] Would merge DevForge routing marker block into: $FilePath"
        return
    }
    if (Test-Path $FilePath) {
        Backup-FileSafe $FilePath | Out-Null
    } else {
        $parent = Split-Path -Parent $FilePath
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    [System.IO.File]::WriteAllText($FilePath, $updated, [System.Text.UTF8Encoding]::new($false))
    Write-Ok "Updated marker block in: $FilePath"
}

function Load-Manifest() {
    if (Test-Path $ManifestPath) {
        return (ConvertTo-HashtableDeep (Get-Content -Path $ManifestPath -Raw | ConvertFrom-Json))
    }
    return [ordered]@{
        version = '1.3.0'
        installedAt = (Get-Date).ToString('o')
        antigravity = [ordered]@{
            installed = $false
            pluginDir = ''
            addedMcpServers = @()
            hooksInstalled = $false
        }
        claudeCode = [ordered]@{
            installed = $false
            skillDir = ''
            claudeMdPath = ''
            addedMcpServers = @()
            hooksInstalled = $false
        }
    }
}

function Save-Manifest($Manifest) {
    if ($DryRun) {
        Write-Info "[DryRun] Would write install manifest: $ManifestPath"
        return
    }
    $parent = Split-Path -Parent $ManifestPath
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
    $Manifest.updatedAt = (Get-Date).ToString('o')
    $json = $Manifest | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText($ManifestPath, $json, [System.Text.UTF8Encoding]::new($false))
}

# --- 1. Detect runtimes & agents ---
Write-Host ""
Write-Host "DevForge Zero-Config Installer v1.3.0" -ForegroundColor White
Write-Host "===================================" -ForegroundColor DarkGray
if ($DryRun) { Write-WarnMsg "DRY-RUN MODE: No files or configs will be modified." }

$Runtimes = [ordered]@{}
foreach ($rt in @('node', 'npm', 'npx', 'python', 'uv', 'uvx', 'git', 'claude', 'docker')) {
    $cmd = Get-Command $rt -ErrorAction SilentlyContinue
    $Runtimes[$rt] = if ($cmd) { $cmd.Source } else { $null }
    $label = if ($cmd) { "FOUND ($($cmd.Source))" } else { 'NOT FOUND' }
    Write-Host ("  Runtime {0,-8}: {1}" -f $rt, $label)
}

if (-not $Runtimes['node'] -or -not $Runtimes['npx']) {
    Write-WarnMsg "Node.js/npx not found. Node-based MCP servers (Context7, Playwright, shadcn, DevTools) will require Node.js."
}
if (-not $Runtimes['uvx']) {
    Write-WarnMsg "uvx not found. Serena MCP is optional and will be skipped unless uv is installed."
}

$AgyRoot = Join-Path $HomeDir '.gemini\config'
$ClaudeRoot = Join-Path $HomeDir '.claude'
$AgyDetected = (Test-Path $AgyRoot) -or (Test-Path (Join-Path $HomeDir '.gemini\antigravity'))
$ClaudeDetected = (Test-Path $ClaudeRoot) -or ($null -ne $Runtimes['claude'])

Write-Host ""
Write-Info "Agent detection: Antigravity=$AgyDetected | Claude Code=$ClaudeDetected"

if ($Target -eq 'auto') {
    if (-not $NonInteractive -and $AgyDetected -and $ClaudeDetected) {
        Write-Host "Choose target: [1] Both (default)  [2] Antigravity only  [3] Claude Code only"
        $choice = Read-Host "Selection"
        switch ($choice) {
            '2' { $Target = 'antigravity' }
            '3' { $Target = 'claude-code' }
            default { $Target = 'both' }
        }
    } elseif ($AgyDetected -and $ClaudeDetected) {
        $Target = 'both'
    } elseif ($AgyDetected) {
        $Target = 'antigravity'
    } elseif ($ClaudeDetected) {
        $Target = 'claude-code'
    } else {
        $Target = 'both'
        Write-WarnMsg "Neither agent directory detected yet; installing templates for both."
    }
}

$InstallAgy = ($Target -eq 'antigravity' -or $Target -eq 'both')
$InstallClaude = ($Target -eq 'claude-code' -or $Target -eq 'both')
$Manifest = Load-Manifest
$HasUvx = ($null -ne $Runtimes['uvx'])

# --- 2. Install into Google Antigravity ---
if ($InstallAgy) {
    Write-Host ""
    Write-Info "Configuring Google Antigravity (profile: $Profile)..."
    $PluginDir = Join-Path $AgyRoot 'plugins\devforge'
    $SkillDir = Join-Path $PluginDir 'skills\devforge'
    $RulesDir = Join-Path $PluginDir 'rules'

    Copy-SkillPayload $SkillDir

    if ($DryRun) {
        Write-Info "[DryRun] Would copy plugin.json and rules/AGENTS.md into $PluginDir"
    } else {
        New-Item -ItemType Directory -Force -Path $RulesDir | Out-Null
        Copy-Item -Path (Join-Path $RootDir 'integrations\antigravity\plugin.json') -Destination (Join-Path $PluginDir 'plugin.json') -Force
        Copy-Item -Path (Join-Path $RootDir 'integrations\antigravity\rules\AGENTS.md') -Destination (Join-Path $RulesDir 'AGENTS.md') -Force
        Write-Ok "Installed Antigravity plugin manifest and minimal AGENTS.md rule"
    }

    if ($IncludeHooks) {
        $dstHook = Join-Path $PluginDir 'hooks.json'
        $hookScriptsDir = Join-Path $PluginDir 'scripts'
        $guardAbs = (Join-Path $hookScriptsDir 'safety_guard.py') -replace '\\', '/'
        if ($DryRun) {
            Write-Info "[DryRun] Would install Antigravity PreToolUse safety hook at $dstHook"
        } else {
            New-Item -ItemType Directory -Force -Path $hookScriptsDir | Out-Null
            Copy-Item -Path (Join-Path $RootDir 'scripts\safety_guard.py') -Destination (Join-Path $hookScriptsDir 'safety_guard.py') -Force
            $agyHookObj = [ordered]@{
                'devforge-safety-gate' = [ordered]@{
                    enabled = $true
                    PreToolUse = @([ordered]@{
                        matcher = 'run_command'
                        hooks = @([ordered]@{
                            type = 'command'
                            command = "python `"$guardAbs`" --agent antigravity"
                            timeout = 5
                        })
                    })
                }
            }
            [System.IO.File]::WriteAllText($dstHook, ($agyHookObj | ConvertTo-Json -Depth 10), [System.Text.UTF8Encoding]::new($false))
            Write-Ok "Installed Antigravity hardened safety hook at plugin root: $dstHook"
        }
        $Manifest.antigravity.hooksInstalled = $true
    }

    if (-not $SkipMcp) {
        $AgyMcpPath = Join-Path $AgyRoot 'mcp_config.json'
        $ServersToAdd = Get-ProfileServers (Join-Path $RootDir 'integrations\antigravity\mcp_config.profiles.json') $Profile $HasUvx
        $ExistingMcp = [ordered]@{ mcpServers = [ordered]@{} }
        if (Test-Path $AgyMcpPath) {
            $parsed = ConvertTo-HashtableDeep (Get-Content -Path $AgyMcpPath -Raw | ConvertFrom-Json)
            if ($null -ne $parsed) {
                $ExistingMcp = $parsed
                if (-not $ExistingMcp.Contains('mcpServers') -or $null -eq $ExistingMcp['mcpServers']) {
                    $ExistingMcp['mcpServers'] = [ordered]@{}
                }
            }
        }
        $addedNow = @()
        foreach ($key in $ServersToAdd.Keys) {
            if ($ExistingMcp['mcpServers'].Contains($key)) {
                Write-Info "Antigravity MCP '$key' already present; preserving existing entry."
            } else {
                $ExistingMcp['mcpServers'][$key] = ConvertTo-HashtableDeep $ServersToAdd[$key]
                $addedNow += $key
            }
        }

        if ($DryRun) {
            Write-Info "[DryRun] Would merge MCP servers into $AgyMcpPath : $($addedNow -join ', ')"
        } else {
            Backup-FileSafe $AgyMcpPath | Out-Null
            New-Item -ItemType Directory -Force -Path $AgyRoot | Out-Null
            $jsonOut = $ExistingMcp | ConvertTo-Json -Depth 12
            [System.IO.File]::WriteAllText($AgyMcpPath, $jsonOut, [System.Text.UTF8Encoding]::new($false))
            Write-Ok "Merged Antigravity MCP config ($($addedNow.Count) added; existing servers preserved)"
        }

        $prevAdded = @($Manifest.antigravity.addedMcpServers)
        $Manifest.antigravity.addedMcpServers = @($prevAdded + $addedNow | Select-Object -Unique)
    }

    $Manifest.antigravity.installed = $true
    $Manifest.antigravity.pluginDir = $PluginDir
}

# --- 3. Install into Anthropic Claude Code ---
if ($InstallClaude) {
    Write-Host ""
    Write-Info "Configuring Anthropic Claude Code (profile: $Profile)..."
    $ClaudeSkillDir = Join-Path $ClaudeRoot 'skills\devforge'
    $ClaudeMdPath = Join-Path $ClaudeRoot 'CLAUDE.md'

    Copy-SkillPayload $ClaudeSkillDir
    Merge-MarkerBlock $ClaudeMdPath (Join-Path $RootDir 'integrations\claude-code\CLAUDE.md.snippet')

    if ($IncludeHooks) {
        $SettingsPath = Join-Path $ClaudeRoot 'settings.json'
        $HookObj = ConvertTo-HashtableDeep (Get-Content -Path (Join-Path $RootDir 'integrations\claude-code\settings.hooks.json') -Raw | ConvertFrom-Json)
        $ExistingSettings = [ordered]@{}
        if (Test-Path $SettingsPath) {
            $parsedS = ConvertTo-HashtableDeep (Get-Content -Path $SettingsPath -Raw | ConvertFrom-Json)
            if ($null -ne $parsedS) { $ExistingSettings = $parsedS }
        }
        $guardCmd = "python `"$($ClaudeSkillDir -replace '\\', '/')/scripts/safety_guard.py`" --agent claude-code"
        if (-not $ExistingSettings.Contains('hooks') -or $null -eq $ExistingSettings['hooks']) {
            $ExistingSettings['hooks'] = [ordered]@{}
        }
        if (-not $ExistingSettings['hooks'].Contains('PreToolUse') -or $null -eq $ExistingSettings['hooks']['PreToolUse']) {
            $ExistingSettings['hooks']['PreToolUse'] = New-Object System.Collections.ArrayList
        } elseif (-not ($ExistingSettings['hooks']['PreToolUse'] -is [System.Collections.ArrayList])) {
            $newArr = New-Object System.Collections.ArrayList
            foreach ($oldItem in $ExistingSettings['hooks']['PreToolUse']) { [void]$newArr.Add($oldItem) }
            $ExistingSettings['hooks']['PreToolUse'] = $newArr
        }
        $alreadyHooked = $false
        foreach ($entry in $ExistingSettings['hooks']['PreToolUse']) {
            if ($entry -and $entry['hooks']) {
                foreach ($h in $entry['hooks']) {
                    if ($h['command'] -like '*safety_guard.py*') { $alreadyHooked = $true }
                }
            }
        }
        if (-not $alreadyHooked) {
            [void]$ExistingSettings['hooks']['PreToolUse'].Add([ordered]@{
                matcher = 'Bash'
                hooks = @([ordered]@{
                    type = 'command'
                    command = $guardCmd
                    timeout = 5
                })
            })
        }
        if ($DryRun) {
            Write-Info "[DryRun] Would merge DevForge PreToolUse hook into $SettingsPath"
        } else {
            Backup-FileSafe $SettingsPath | Out-Null
            New-Item -ItemType Directory -Force -Path $ClaudeRoot | Out-Null
            [System.IO.File]::WriteAllText($SettingsPath, ($ExistingSettings | ConvertTo-Json -Depth 12), [System.Text.UTF8Encoding]::new($false))
            Write-Ok "Merged Claude Code safety hook into: $SettingsPath"
        }
        $Manifest.claudeCode.hooksInstalled = $true
    }

    if (-not $SkipMcp) {
        $ServersToAddCC = Get-ProfileServers (Join-Path $RootDir 'integrations\claude-code\mcp.profiles.json') $Profile $HasUvx
        $addedCC = @()
        # Merge directly into ~/.claude.json to avoid Windows PowerShell 5.1 stripping inner quotes
        # when passing JSON strings to native CLI executables (claude mcp add-json).
        $ClaudeJsonPath = Join-Path $HomeDir '.claude.json'
        $ExistingCC = [ordered]@{ mcpServers = [ordered]@{} }
        if (Test-Path $ClaudeJsonPath) {
            $parsedCC = ConvertTo-HashtableDeep (Get-Content -Path $ClaudeJsonPath -Raw | ConvertFrom-Json)
            if ($null -ne $parsedCC) {
                $ExistingCC = $parsedCC
                if (-not $ExistingCC.Contains('mcpServers') -or $null -eq $ExistingCC['mcpServers']) {
                    $ExistingCC['mcpServers'] = [ordered]@{}
                }
            }
        }
        foreach ($key in $ServersToAddCC.Keys) {
            if ($ExistingCC['mcpServers'].Contains($key)) {
                Write-Info "Claude Code MCP '$key' already registered; preserving existing entry."
            } else {
                $ExistingCC['mcpServers'][$key] = ConvertTo-HashtableDeep $ServersToAddCC[$key]
                $addedCC += $key
            }
        }
        if ($DryRun) {
            Write-Info "[DryRun] Would merge Claude Code MCP servers into $ClaudeJsonPath : $($addedCC -join ', ')"
        } else {
            Backup-FileSafe $ClaudeJsonPath | Out-Null
            [System.IO.File]::WriteAllText($ClaudeJsonPath, ($ExistingCC | ConvertTo-Json -Depth 12), [System.Text.UTF8Encoding]::new($false))
            Write-Ok "Merged Claude Code MCP config ($($addedCC.Count) added; existing servers preserved)"
        }
        $prevCC = @($Manifest.claudeCode.addedMcpServers)
        $Manifest.claudeCode.addedMcpServers = @($prevCC + $addedCC | Select-Object -Unique)
    }

    $Manifest.claudeCode.installed = $true
    $Manifest.claudeCode.skillDir = $ClaudeSkillDir
    $Manifest.claudeCode.claudeMdPath = $ClaudeMdPath
}

Save-Manifest $Manifest

Write-Host ""
Write-Host "Installation Summary" -ForegroundColor White
Write-Host "--------------------" -ForegroundColor DarkGray
Write-Host "  Target:       $Target"
Write-Host "  Profile:      $Profile"
Write-Host "  DryRun:       $DryRun"
Write-Host "  Hooks:        $IncludeHooks"
Write-Host "  MCP Skipped:  $SkipMcp"
if (-not $DryRun -and (Test-Path $BackupRoot)) {
    Write-Host "  Backups:      $BackupRoot"
}
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor White
Write-Host "  1. Start developing immediately — zero optional OAuth logins or API keys required."
Write-Host "     Optional MCPs automatically fall back to local/public tools (git, SQLite/Postgres, shadcn, official docs, native search)."
Write-Host "  2. Optional: run '.\scripts\doctor.ps1' to view operational vs fallback capability tiers."
Write-Host ""
