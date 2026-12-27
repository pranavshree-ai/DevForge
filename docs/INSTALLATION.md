# Installation Guide

DevForge supports **Windows PowerShell 5.1+**, **macOS**, and **Linux** without requiring administrator privileges.

## Prerequisites

- **Recommended**: Node.js LTS (`>= 18`) + `npm`/`npx`, Python `3.9+`, Git
- **Optional**: `uv` / `uvx` (only needed for Serena MCP; native search fallback works without it)
- **Optional**: Docker (only if running GitHub MCP locally instead of the hosted remote endpoint)

## Windows (PowerShell)

```powershell
# 1. Preview without touching any file
.\scripts\install.ps1 -DryRun

# 2. Interactive install (auto-detects Antigravity and Claude Code)
.\scripts\install.ps1

# 3. Non-interactive install examples
.\scripts\install.ps1 -Target both -Profile core -NonInteractive
.\scripts\install.ps1 -Target antigravity -Profile design -NonInteractive
.\scripts\install.ps1 -Target claude-code -Profile infra -IncludeHooks -NonInteractive
```

### Profiles

| Profile | MCP Servers Added | Notes |
| :--- | :--- | :--- |
| `core` *(default)* | `context7`, `playwright` | Minimal overhead; covers docs + visual verification |
| `design` | `core` + `shadcn`, `figma` | Adds component registry + Figma remote OAuth |
| `testing` | `core` + `chrome-devtools` | Adds CDP console/network/perf traces |
| `infra` | `core` + `github` (read-only), `supabase` (read-only), `vercel`, `sentry` | Read-only production defaults; OAuth required |
| `full` | All above (+ `serena` if `uvx` is installed) | Highest startup footprint |

## macOS / Linux

```bash
chmod +x scripts/install.sh scripts/doctor.sh
./scripts/install.sh --dry-run
./scripts/install.sh --target both --profile core
```

## Updating & Uninstalling

```powershell
# Safe idempotent update (backs up existing configs)
.\scripts\update.ps1 -Target both -Profile core

# Safe uninstall (removes only DevForge-owned files & manifest-recorded MCP entries)
.\scripts\uninstall.ps1 -DryRun
.\scripts\uninstall.ps1
```

Backups are stored under `~/.devforge/backups/<timestamp>/` and are never deleted by uninstall.
