<#
.SYNOPSIS
    DevForge Diagnostics & Health Check (Windows).
#>
[CmdletBinding()]
param(
    [switch]$Network,
    [switch]$ProbeStdio,
    [string]$Only = '',
    [switch]$Json
)

$ErrorActionPreference = 'Stop'
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyScript = Join-Path $ScriptDir 'mcp_health.py'

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $py) {
    Write-Error "Python 3 is required to run doctor.ps1."
    exit 1
}

$argsList = @($PyScript)
if ($Network) { $argsList += '--network' }
if ($ProbeStdio) { $argsList += '--probe-stdio' }
if ($Only -ne '') { $argsList += '--only'; $argsList += $Only }
if ($Json) { $argsList += '--json' }

& $py.Source @argsList
exit $LASTEXITCODE
