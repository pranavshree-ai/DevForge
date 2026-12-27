# Compatibility Matrix

Verified as of **2026-12-19**.

## Host Agents

| Feature | Google Antigravity | Anthropic Claude Code (`2.1.325`) |
| :--- | :--- | :--- |
| **Global skill path** | `~/.gemini/config/plugins/devforge/skills/devforge/SKILL.md` | `~/.claude/skills/devforge/SKILL.md` |
| **Workspace skill path** | `.agents/skills/devforge/SKILL.md` | `.claude/skills/devforge/SKILL.md` |
| **Automatic discovery** | Supported via `SKILL.md` + minimal `rules/AGENTS.md` | Supported via `SKILL.md` + `~/.claude/CLAUDE.md` snippet |
| **Explicit `/devforge` override** | Supported | Supported |
| **Stdio MCP transport** | Supported (`mcp_config.json`) | Supported (`claude mcp add-json` / `.mcp.json`) |
| **Streamable HTTP MCP** | Supported (`url` key) | Supported (`type: "http"`, `url` key) |
| **Legacy HTTP+SSE (`/sse`)** | Not supported (use `mcp-remote` bridge) | Supported, but Streamable HTTP preferred |
| **Dynamic per-turn MCP loading** | No — use configuration profiles | No — use configuration profiles |
| **Lifecycle safety hooks** | `hooks.json` at plugin root (`PreToolUse`, camelCase JSON) | `settings.json` (`hooks.PreToolUse`) |

## Operating Systems

| OS | Installer | Doctor | Notes |
| :--- | :--- | :--- | :--- |
| **Windows 10/11 (PowerShell 5.1+)** | `scripts/install.ps1` | `scripts/doctor.ps1` | Primary tested platform. Uses `python` (avoids Store `python3` alias). |
| **macOS** | `scripts/install.sh` | `scripts/doctor.sh` | Requires `python3`; MCP merge guidance printed. |
| **Linux** | `scripts/install.sh` | `scripts/doctor.sh` | Requires `python3`; MCP merge guidance printed. |

## All 15 Integrations

| # | Integration | Type | Transport | Pinned Version / Source | License | Auth |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | UI/UX Pro Max Skill | skill-reference | local | GitHub `nextlevelbuilder/ui-ux-pro-max-skill` | MIT | None |
| 2 | Anthropic Frontend Design Skill | skill-reference | local | GitHub `anthropics/skills` (`frontend-design`) | Apache-2.0 | None |
| 3 | Figma MCP | mcp-server | Streamable HTTP | `https://mcp.figma.com/mcp` | Proprietary (Figma) | OAuth 2.1 |
| 4 | shadcn MCP | mcp-server | stdio | `shadcn@4.24.1` | MIT | None |
| 5 | 21st.dev Magic MCP | mcp-server | stdio | `@21st-dev/magic@0.2.3` *(legacy proxy)* | ISC | API key |
| 6 | Context7 MCP | mcp-server | stdio / HTTP | `@upstash/context7-mcp@4.9.15` | MIT | Optional key |
| 7 | Serena MCP | mcp-server | stdio | `uvx` from `oraios/serena` | GPL-3.0-or-later (SolidLSP: MIT) | None |
| 8 | Vercel Agent Skills | skill-reference | local | GitHub `vercel-labs/agent-skills` | MIT | None |
| 9 | GitHub MCP | mcp-server | HTTP / Docker | `api.githubcopilot.com/mcp/readonly` | MIT | OAuth / PAT |
| 10 | Playwright MCP | mcp-server | stdio | `@playwright/mcp@0.0.88` | Apache-2.0 | None |
| 11 | Chrome DevTools MCP | mcp-server | stdio | `chrome-devtools-mcp@1.17.0` | BSD-3-Clause | None |
| 12 | Supabase MCP | mcp-server | HTTP / stdio | `@supabase/mcp-server-supabase@0.22.0` | Apache-2.0 | OAuth / PAT |
| 13 | Vercel MCP | mcp-server | Streamable HTTP | `https://mcp.vercel.com` | Proprietary (Vercel) | OAuth 2.1 |
| 14 | Sentry MCP | mcp-server | HTTP / stdio | `@sentry/mcp-server@4.9.0` | FSL-1.1-ALv2 | OAuth / Token |
| 15 | DevForge Fast Execution Engine | native-engine | native | `1.0.0` (built-in) | MIT | None |
