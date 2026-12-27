# Anthropic Claude Code Integration

Verified against Claude Code CLI `2.1.325` and official Anthropic documentation.

## Installation Locations

- **User-level skill**: `~/.claude/skills/devforge/` (`SKILL.md`, `references/`, `scripts/`)
  - Automatically discovered by Claude Code at startup; also invocable manually as `/devforge`.
- **Project-level alternative**: `.claude/skills/devforge/`
- **Routing rule**: Marker-delimited block (`<!-- DEVFORGE:BEGIN -->` ... `<!-- DEVFORGE:END -->`) appended cleanly to `~/.claude/CLAUDE.md` without altering existing instructions.
- **MCP servers**: Registered at user scope via `claude mcp add-json --scope user <name> <json>` (or project `.mcp.json`). Use `claude mcp list` to inspect and `claude mcp login <name>` for OAuth HTTP servers.
- **Optional hooks**: `PreToolUse` safety hook merged into `~/.claude/settings.json` only when explicitly enabled with `-IncludeHooks`.

## Notes & Limitations

- Claude Code connects to configured MCP servers at session start; use DevForge profiles (`core`, `design`, `testing`, `infra`) rather than enabling heavy unused servers globally.
- On Windows, use `python` (not `python3` Microsoft Store alias) for hook commands; the installer handles platform detection.
- Existing skills in `~/.claude/skills/` (such as `swiftcode*`) are untouched.
