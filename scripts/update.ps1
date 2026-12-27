<#
.SYNOPSIS
    DevForge Safe Updater (Windows).
.DESCRIPTION
    Re-applies the DevForge unified skill payload and rules cleanly while preserving
    all existing user configurations and creating timestamped backups.
#>
[CmdletBinding()]
param(
    [ValidateSet('antigravity', 'claude-code', 'both', 'auto')]
    [string]$Target = 'auto',
    [ValidateSet('core', 'design', 'testing', 'infra', 'full')]
    [string]$Profile = 'core',
    [switch]$DryRun,
    [switch]$SkipMcp,
    [switch]$IncludeHooks,
    [string]$HomeOverride = ''
)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallScript = Join-Path $ScriptDir 'install.ps1'

Write-Host "[DevForge] Updating DevForge installation..." -ForegroundColor Cyan
$params = @{
    Target = $Target
    Profile = $Profile
    NonInteractive = $true
}
if ($DryRun) { $params['DryRun'] = $true }
if ($SkipMcp) { $params['SkipMcp'] = $true }
if ($IncludeHooks) { $params['IncludeHooks'] = $true }
if ($HomeOverride -ne '') { $params['HomeOverride'] = $HomeOverride }

& $InstallScript @params
exit $LASTEXITCODE
