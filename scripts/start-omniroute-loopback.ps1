<#
.SYNOPSIS
    Starts OmniRoute bound to loopback (127.0.0.1:20128) using user-local Node.js v22.24.0.
    Does NOT modify Machine PATH, ANTHROPIC_BASE_URL, or existing Node.js installations.
#>
$ErrorActionPreference = 'Stop'
$NodeDir = Join-Path $env:USERPROFILE '.local\node-v22.24.0'
if (-not (Test-Path (Join-Path $NodeDir 'node.exe'))) {
    throw "Verified Node.js v22.24.0 not found at $NodeDir"
}
$env:Path = "$NodeDir;$env:Path"
$env:OMNIROUTE_SERVER_HOST = '127.0.0.1'

# Avoid starting a second instance if port 20128 is already healthy
try {
    $resp = Invoke-WebRequest -Uri 'http://127.0.0.1:20128/api/health' -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
    if ($resp.StatusCode -eq 200) {
        Write-Host "[OmniRoute] Already running and healthy on http://127.0.0.1:20128" -ForegroundColor Green
        exit 0
    }
} catch { }

Write-Host "[OmniRoute] Starting on http://127.0.0.1:20128 with Node $(& "$NodeDir\node.exe" -v)..." -ForegroundColor Cyan
& omniroute serve
