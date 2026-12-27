# Troubleshooting

## Common Issues & Fixes

### 1. `uvx` / Serena MCP shows `Missing dependency`
- **Cause**: `uv` is not installed on the machine.
- **Fix**: Install `uv` from https://docs.astral.sh/uv/ if you want AST/LSP symbol refactoring. Otherwise DevForge automatically falls back to native agent search with zero errors.

### 2. Remote MCP server shows `Authentication required`
- **Cause**: Remote endpoint is live and reachable, but OAuth 2.1 has not been completed in your agent client.
- **Fix**: Run `claude mcp login <server>` (Claude Code) or open **MCP Servers** in Antigravity to sign in. See [AUTHENTICATION.md](AUTHENTICATION.md).

### 3. `python3` opens the Microsoft Store on Windows
- **Cause**: Windows App Execution Alias shadows `python3`.
- **Fix**: DevForge scripts (`doctor.ps1`, `install.ps1`, hooks) use `python` on Windows automatically. Ensure Python 3.9+ is installed and on `PATH`.

### 4. Playwright / Chrome DevTools MCP times out on first launch
- **Cause**: `npx` downloads the package and/or Chromium binary on first execution.
- **Fix**: Run `npx -y @playwright/mcp@0.0.88 --help` once to warm the npm cache, then re-run `.\scripts\doctor.ps1 -ProbeStdio -Only playwright-mcp`.

### 5. Antigravity plugin hooks not firing
- **Cause**: For native Antigravity plugins (`plugin.json`), `hooks.json` **must** live directly at `<plugin_dir>/hooks.json` (not `hooks/hooks.json`).
- **Fix**: Re-run `.\scripts\install.ps1 -Target antigravity -IncludeHooks` — DevForge places `hooks.json` at the plugin root automatically.

### 6. Rollback after an unexpected config issue
- **Fix**: Restore the timestamped backup from `~/.devforge/backups/<timestamp>/` or run `.\scripts\uninstall.ps1`.
