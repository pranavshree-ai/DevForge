# Google Antigravity Integration

Verified against Antigravity's built-in `agy-customizations` documentation (`docs/skills.md`, `docs/rules.md`, `docs/mcp_servers.md`, `docs/hooks.md`, `docs/plugins.md`).

## Discovery Locations

- **Global plugin (recommended by DevForge installer)**: `~/.gemini/config/plugins/devforge/`
  - `plugin.json` — Plugin manifest
  - `skills/devforge/SKILL.md` — Single unified DevForge skill + `references/` + `scripts/`
  - `rules/AGENTS.md` — Minimal always-on routing rule (merged into Antigravity rules, deduplicated by path)
  - `hooks.json` — Optional `PreToolUse` safety gate (placed directly at plugin root, as required for native plugins)
- **Global MCP config**: `~/.gemini/config/mcp_config.json` (merged without removing existing servers; DevForge backs up the file first).
- **Workspace alternative**: `.agents/skills/devforge/` and `.agents/rules/` / `AGENTS.md`.

## Notes & Limitations

- Antigravity loads MCP servers from `mcp_config.json` at session/plugin load time (no dynamic per-turn hot-loading). DevForge uses configuration **profiles** (`core`, `design`, `testing`, `infra`, `full`) so unused heavy servers are not loaded unnecessarily.
- Streamable HTTP endpoints use the `url` key (legacy HTTP+SSE `/sse` is not supported).
- Remote OAuth servers (`figma`, `github`, `supabase`, `vercel`, `sentry`) require authentication via Antigravity's MCP Servers panel / sign-in flow.
- Antigravity `PreToolUse` hooks use camelCase JSON (`toolCall.name`, `toolCall.args.CommandLine`) and emit `{"decision": "ask" | "allow" | "deny", "reason": "..."}`.
