<#
.SYNOPSIS
    DevForge Safe Uninstaller (Windows).
.DESCRIPTION
    Removes only DevForge-owned skill directories, plugin folders, marker blocks,
    hooks, and MCP entries recorded in ~/.devforge/install-manifest.json.
    Never deletes pre-existing user MCP servers, skills, or settings.
#>
[CmdletBinding()]
param(
    [switch]$DryRun,
    [string]$HomeOverride = ''
)

$ErrorActionPreference = 'Stop'
$HomeDir = if ($HomeOverride -ne '') { $HomeOverride } else { $env:USERPROFILE }
$ManifestPath = Join-Path $HomeDir '.devforge\install-manifest.json'
$BeginMarker = '<!-- DEVFORGE:BEGIN -->'
$EndMarker = '<!-- DEVFORGE:END -->'

function Write-Info([string]$Msg) { Write-Host "[DevForge] $Msg" -ForegroundColor Cyan }
function Write-Ok([string]$Msg)   { Write-Host "[OK]       $Msg" -ForegroundColor Green }

function ConvertTo-HashtableDeep($Obj) {
    if ($null -eq $Obj) { return $null }
    if ($Obj -is [System.Management.Automation.PSCustomObject]) {
        $ht = [ordered]@{}
        foreach ($p in $Obj.PSObject.Properties) { $ht[$p.Name] = ConvertTo-HashtableDeep $p.Value }
        return $ht
    }
    if ($Obj -is [System.Collections.IList]) {
        $arr = New-Object System.Collections.ArrayList
        foreach ($i in $Obj) { [void]$arr.Add((ConvertTo-HashtableDeep $i)) }
        return ,$arr
    }
    return $Obj
}

if (-not (Test-Path $ManifestPath)) {
    Write-Info "No install manifest found at $ManifestPath. Nothing to uninstall."
    exit 0
}

$Manifest = ConvertTo-HashtableDeep (Get-Content -Path $ManifestPath -Raw | ConvertFrom-Json)

# 1. Remove Antigravity plugin & manifest-recorded MCP servers
if ($Manifest.antigravity -and $Manifest.antigravity.installed) {
    $pluginDir = $Manifest.antigravity.pluginDir
    if ($pluginDir -and (Test-Path $pluginDir)) {
        if ($DryRun) { Write-Info "[DryRun] Would remove Antigravity plugin dir: $pluginDir" }
        else { Remove-Item -Path $pluginDir -Recurse -Force; Write-Ok "Removed Antigravity plugin: $pluginDir" }
    }
    $agyMcpPath = Join-Path $HomeDir '.gemini\config\mcp_config.json'
    $addedAgy = @($Manifest.antigravity.addedMcpServers)
    if ($addedAgy.Count -gt 0 -and (Test-Path $agyMcpPath)) {
        $mcpData = ConvertTo-HashtableDeep (Get-Content -Path $agyMcpPath -Raw | ConvertFrom-Json)
        if ($mcpData -and $mcpData.Contains('mcpServers')) {
            foreach ($k in $addedAgy) {
                if ($mcpData['mcpServers'].Contains($k)) {
                    $mcpData['mcpServers'].Remove($k)
                }
            }
            if ($DryRun) { Write-Info "[DryRun] Would remove DevForge MCP entries from $agyMcpPath : $($addedAgy -join ', ')" }
            else {
                [System.IO.File]::WriteAllText($agyMcpPath, ($mcpData | ConvertTo-Json -Depth 12), [System.Text.UTF8Encoding]::new($false))
                Write-Ok "Removed DevForge-added Antigravity MCP entries (pre-existing entries preserved)"
            }
        }
    }
}

# 2. Remove Claude Code skill, marker block, hooks & manifest-recorded MCP servers
if ($Manifest.claudeCode -and $Manifest.claudeCode.installed) {
    $ccSkill = $Manifest.claudeCode.skillDir
    if ($ccSkill -and (Test-Path $ccSkill)) {
        if ($DryRun) { Write-Info "[DryRun] Would remove Claude Code skill dir: $ccSkill" }
        else { Remove-Item -Path $ccSkill -Recurse -Force; Write-Ok "Removed Claude Code skill: $ccSkill" }
    }

    $claudeMd = $Manifest.claudeCode.claudeMdPath
    if ($claudeMd -and (Test-Path $claudeMd)) {
        $content = Get-Content -Path $claudeMd -Raw
        $pattern = '(?s)\r?\n?\r?\n?' + [regex]::Escape($BeginMarker) + '.*?' + [regex]::Escape($EndMarker) + '\r?\n?'
        if ($content -match $pattern) {
            $cleaned = ([regex]::Replace($content, $pattern, "`r`n")).Trim()
            if ($DryRun) { Write-Info "[DryRun] Would remove DevForge marker block from: $claudeMd" }
            else {
                $finalOut = if ($cleaned.Length -gt 0) { $cleaned + "`r`n" } else { '' }
                [System.IO.File]::WriteAllText($claudeMd, $finalOut, [System.Text.UTF8Encoding]::new($false))
                Write-Ok "Removed DevForge marker block from: $claudeMd"
            }
        }
    }

    if ($Manifest.claudeCode.hooksInstalled) {
        $settingsPath = Join-Path $HomeDir '.claude\settings.json'
        if (Test-Path $settingsPath) {
            $sData = ConvertTo-HashtableDeep (Get-Content -Path $settingsPath -Raw | ConvertFrom-Json)
            if ($sData -and $sData.Contains('hooks') -and $sData['hooks'].Contains('PreToolUse')) {
                $filtered = @()
                foreach ($entry in $sData['hooks']['PreToolUse']) {
                    $keep = $true
                    if ($entry -and $entry['hooks']) {
                        foreach ($h in $entry['hooks']) {
                            if ($h['command'] -like '*safety_guard.py*') { $keep = $false }
                        }
                    }
                    if ($keep) { $filtered += ,$entry }
                }
                $sData['hooks']['PreToolUse'] = $filtered
                if ($DryRun) { Write-Info "[DryRun] Would remove DevForge hook from: $settingsPath" }
                else {
                    [System.IO.File]::WriteAllText($settingsPath, ($sData | ConvertTo-Json -Depth 12), [System.Text.UTF8Encoding]::new($false))
                    Write-Ok "Removed DevForge hook from: $settingsPath"
                }
            }
        }
    }

    $addedCC = @($Manifest.claudeCode.addedMcpServers)
    if ($addedCC.Count -gt 0) {
        $claudeCmd = Get-Command claude -ErrorAction SilentlyContinue
        if ($HomeOverride -eq '' -and $null -ne $claudeCmd) {
            foreach ($k in $addedCC) {
                if ($DryRun) { Write-Info "[DryRun] Would run: claude mcp remove --scope user $k" }
                else { & claude mcp remove --scope user $k 2>$null | Out-Null; Write-Ok "Removed Claude Code MCP server: $k" }
            }
        } else {
            $ccJsonPath = Join-Path $HomeDir '.claude.json'
            if (Test-Path $ccJsonPath) {
                $ccData = ConvertTo-HashtableDeep (Get-Content -Path $ccJsonPath -Raw | ConvertFrom-Json)
                if ($ccData -and $ccData.Contains('mcpServers')) {
                    foreach ($k in $addedCC) {
                        if ($ccData['mcpServers'].Contains($k)) { $ccData['mcpServers'].Remove($k) }
                    }
                    if ($DryRun) { Write-Info "[DryRun] Would remove DevForge MCP entries from $ccJsonPath" }
                    else {
                        [System.IO.File]::WriteAllText($ccJsonPath, ($ccData | ConvertTo-Json -Depth 12), [System.Text.UTF8Encoding]::new($false))
                        Write-Ok "Removed DevForge-added Claude Code MCP entries from $ccJsonPath"
                    }
                }
            }
        }
    }
}

if ($DryRun) {
    Write-Info "[DryRun] Would remove manifest: $ManifestPath"
} else {
    Remove-Item -Path $ManifestPath -Force
    Write-Ok "Removed install manifest (backups preserved under ~/.devforge/backups/)"
}
