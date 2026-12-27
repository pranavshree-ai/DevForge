<#
.SYNOPSIS
    OPTIONAL: Registers/unregisters a Windows user-level Scheduled Task (at logon, no admin)
    to launch OmniRoute bound to loopback (127.0.0.1:20128).
    NOT enabled automatically — requires explicit user confirmation.
#>
[CmdletBinding()]
param(
    [switch]$Enable,
    [switch]$Disable,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$TaskName = 'DevForge-OmniRoute-Loopback'
$ScriptPath = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'start-omniroute-loopback.ps1'

if ($Disable) {
    if ($DryRun) {
        Write-Host "[DryRun] Would unregister scheduled task: $TaskName"
        exit 0
    }
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "[OK] Disabled/removed user-level startup task: $TaskName" -ForegroundColor Green
    exit 0
}

if (-not $Enable) {
    Write-Host "Specify -Enable (requires your confirmation) or -Disable. Use -DryRun to preview." -ForegroundColor Yellow
    Write-Host "  Task Name : $TaskName"
    Write-Host "  Trigger   : AtLogOn (current user only, RunLevel Limited, no admin)"
    Write-Host "  Action    : powershell.exe -WindowStyle Hidden -NoProfile -ExecutionPolicy Bypass -File `"$ScriptPath`""
    Write-Host "  Bind Host : 127.0.0.1:20128 (loopback only)"
    exit 0
}

if ($DryRun) {
    Write-Host "[DryRun] Would register user-level task '$TaskName' running '$ScriptPath' at logon (loopback only)."
    exit 0
}

$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-WindowStyle Hidden -NoProfile -ExecutionPolicy Bypass -File `"$ScriptPath`""
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
Write-Host "[OK] Registered user-level startup task: $TaskName (loopback 127.0.0.1:20128)" -ForegroundColor Green
