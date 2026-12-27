<#
.SYNOPSIS
    Sandboxed end-to-end test of install.ps1, update.ps1, and uninstall.ps1.
    Uses a temporary -HomeOverride directory so real user configs are never touched.
#>
$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$Install = Join-Path $RootDir 'scripts\install.ps1'
$Update = Join-Path $RootDir 'scripts\update.ps1'
$Uninstall = Join-Path $RootDir 'scripts\uninstall.ps1'

$Sandbox = Join-Path ([System.IO.Path]::GetTempPath()) ("devforge-test-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory -Force -Path $Sandbox | Out-Null

function Assert-True([bool]$Cond, [string]$Message) {
    if (-not $Cond) { throw "ASSERT FAILED: $Message" }
    Write-Host "[PASS] $Message" -ForegroundColor Green
}

try {
    # Seed pre-existing Antigravity and Claude Code configs that MUST be preserved
    $agyCfg = Join-Path $Sandbox '.gemini\config'
    $ccCfg = Join-Path $Sandbox '.claude'
    New-Item -ItemType Directory -Force -Path $agyCfg, (Join-Path $ccCfg 'skills\existing-skill') | Out-Null

    '{"mcpServers":{"StitchMCP":{"url":"https://example.invalid/mcp"}}}' | Set-Content (Join-Path $agyCfg 'mcp_config.json') -Encoding UTF8
    '{"model":"test-model","theme":"dark"}' | Set-Content (Join-Path $ccCfg 'settings.json') -Encoding UTF8
    "# Existing User CLAUDE.md`r`nKeep this line intact." | Set-Content (Join-Path $ccCfg 'CLAUDE.md') -Encoding UTF8
    "---\r\nname: existing-skill\r\n---\r\n" | Set-Content (Join-Path $ccCfg 'skills\existing-skill\SKILL.md') -Encoding UTF8
    '{"mcpServers":{"user-custom":{"command":"echo","args":["hi"]}}}' | Set-Content (Join-Path $Sandbox '.claude.json') -Encoding UTF8

    # 1. DryRun makes zero changes
    & $Install -Target both -Profile core -DryRun -NonInteractive -IncludeHooks -HomeOverride $Sandbox | Out-Null
    Assert-True (-not (Test-Path (Join-Path $agyCfg 'plugins\devforge'))) "DryRun does not create Antigravity plugin"
    Assert-True (-not (Test-Path (Join-Path $ccCfg 'skills\devforge'))) "DryRun does not create Claude Code skill"

    # 2. Full sandboxed install
    & $Install -Target both -Profile core -NonInteractive -IncludeHooks -HomeOverride $Sandbox | Out-Null
    Assert-True (Test-Path (Join-Path $agyCfg 'plugins\devforge\plugin.json')) "Antigravity plugin.json installed"
    Assert-True (Test-Path (Join-Path $agyCfg 'plugins\devforge\hooks.json')) "Antigravity hooks.json installed at plugin root"
    Assert-True (Test-Path (Join-Path $agyCfg 'plugins\devforge\skills\devforge\SKILL.md')) "Antigravity unified SKILL.md installed"
    Assert-True (Test-Path (Join-Path $ccCfg 'skills\devforge\SKILL.md')) "Claude Code unified SKILL.md installed"

    $agyMcp = Get-Content (Join-Path $agyCfg 'mcp_config.json') -Raw | ConvertFrom-Json
    Assert-True ($null -ne $agyMcp.mcpServers.StitchMCP) "Pre-existing Antigravity StitchMCP preserved"
    Assert-True ($null -ne $agyMcp.mcpServers.context7) "DevForge added context7 to Antigravity"
    Assert-True ($null -ne $agyMcp.mcpServers.playwright) "DevForge added playwright to Antigravity"

    $ccSettings = Get-Content (Join-Path $ccCfg 'settings.json') -Raw | ConvertFrom-Json
    Assert-True ($ccSettings.model -eq 'test-model') "Pre-existing Claude settings.model preserved"
    Assert-True ($ccSettings.hooks.PreToolUse.Count -eq 1) "Claude Code PreToolUse hook added"

    $claudeMd = Get-Content (Join-Path $ccCfg 'CLAUDE.md') -Raw
    Assert-True ($claudeMd -match 'Keep this line intact') "Existing CLAUDE.md content preserved"
    Assert-True ($claudeMd -match 'DEVFORGE:BEGIN') "DevForge marker block inserted into CLAUDE.md"

    $ccJson = Get-Content (Join-Path $Sandbox '.claude.json') -Raw | ConvertFrom-Json
    Assert-True ($null -ne $ccJson.mcpServers.'user-custom') "Pre-existing Claude MCP server preserved"
    Assert-True ($null -ne $ccJson.mcpServers.context7) "DevForge added context7 to Claude Code"

    $backups = Get-ChildItem (Join-Path $Sandbox '.devforge\backups') -Recurse -File
    Assert-True ($backups.Count -ge 2) "Backup files created before modifying configs"

    # 3. Idempotent re-run / update does not duplicate markers or hooks
    & $Update -Target both -Profile core -IncludeHooks -HomeOverride $Sandbox | Out-Null
    $claudeMdAfter = Get-Content (Join-Path $ccCfg 'CLAUDE.md') -Raw
    $markerCount = ([regex]::Matches($claudeMdAfter, 'DEVFORGE:BEGIN')).Count
    Assert-True ($markerCount -eq 1) "Idempotent update keeps exactly 1 marker block"
    $ccSettingsAfter = Get-Content (Join-Path $ccCfg 'settings.json') -Raw | ConvertFrom-Json
    Assert-True ($ccSettingsAfter.hooks.PreToolUse.Count -eq 1) "Idempotent update does not duplicate PreToolUse hook"

    # 4. Safe uninstall removes DevForge only and preserves user state
    & $Uninstall -HomeOverride $Sandbox | Out-Null
    Assert-True (-not (Test-Path (Join-Path $agyCfg 'plugins\devforge'))) "Uninstall removed Antigravity plugin"
    Assert-True (-not (Test-Path (Join-Path $ccCfg 'skills\devforge'))) "Uninstall removed Claude Code DevForge skill"
    Assert-True (Test-Path (Join-Path $ccCfg 'skills\existing-skill\SKILL.md')) "Uninstall preserved existing user skill"

    $agyMcpEnd = Get-Content (Join-Path $agyCfg 'mcp_config.json') -Raw | ConvertFrom-Json
    Assert-True ($null -ne $agyMcpEnd.mcpServers.StitchMCP) "Uninstall preserved StitchMCP"
    Assert-True ($null -eq $agyMcpEnd.mcpServers.context7) "Uninstall removed DevForge-added context7 from Antigravity"

    $ccJsonEnd = Get-Content (Join-Path $Sandbox '.claude.json') -Raw | ConvertFrom-Json
    Assert-True ($null -ne $ccJsonEnd.mcpServers.'user-custom') "Uninstall preserved user-custom Claude MCP"
    Assert-True ($null -eq $ccJsonEnd.mcpServers.context7) "Uninstall removed DevForge-added context7 from Claude Code"

    $claudeMdEnd = Get-Content (Join-Path $ccCfg 'CLAUDE.md') -Raw
    Assert-True ($claudeMdEnd -match 'Keep this line intact') "Uninstall preserved original CLAUDE.md"
    Assert-True ($claudeMdEnd -notmatch 'DEVFORGE:BEGIN') "Uninstall removed DevForge marker block"

    Write-Host "`nALL SANDBOXED INSTALL LIFECYCLE TESTS PASSED." -ForegroundColor Green
}
finally {
    if (Test-Path $Sandbox) {
        Remove-Item -Path $Sandbox -Recurse -Force
    }
}
