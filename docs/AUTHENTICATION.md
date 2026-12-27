# Authentication Guide

DevForge **never** stores API keys, PATs, or credentials inside `SKILL.md`, committed MCP configs, logs, or docs.

## OAuth 2.1 Remote Servers (Recommended)

These integrations use hosted Streamable HTTP endpoints with browser-based OAuth 2.1 login handled by your host client:

| Integration | Endpoint | Read-Only Default | How to Authenticate |
| :--- | :--- | :--- | :--- |
| **Figma MCP** | `https://mcp.figma.com/mcp` | Yes | **Claude Code**: `claude mcp login figma` (or `/mcp`). **Antigravity**: MCP Servers panel → sign in. |
| **GitHub MCP** | `https://api.githubcopilot.com/mcp/readonly` | Yes (`/readonly`) | OAuth via host client, or optional `GITHUB_PERSONAL_ACCESS_TOKEN` env var (least-privilege fine-grained token). |
| **Supabase MCP** | `https://mcp.supabase.com/mcp?read_only=true&features=docs,database,debugging` | Yes (`read_only=true`) | OAuth via host client, or optional `SUPABASE_ACCESS_TOKEN` env var. |
| **Vercel MCP** | `https://mcp.vercel.com` | Yes (confirm writes) | OAuth via host client (`claude mcp login vercel` / Antigravity MCP panel). |
| **Sentry MCP** | `https://mcp.sentry.dev/mcp` | Yes | OAuth via host client, or optional `SENTRY_AUTH_TOKEN` env var. |

## Environment-Variable / Optional Integrations

| Integration | Env Var | Notes |
| :--- | :--- | :--- |
| **Context7 MCP** | `CONTEXT7_API_KEY` *(optional)* | Works without a key; key raises rate limits. |
| **21st.dev Magic MCP** | `TWENTY_FIRST_API_KEY` *(required if enabled)* | Legacy compatibility proxy (`@21st-dev/magic@0.2.3`); unified into 21st MCP (`21st.dev/mcp`). |

Set env vars in your OS environment or user secret manager (never commit `.env` files to git).

## Integrations Requiring Zero Authentication

- UI/UX Pro Max Skill (integrated reference rules)
- Anthropic Frontend Design Skill (integrated reference rules)
- shadcn MCP (`npx -y shadcn@4.24.1 mcp`)
- Serena MCP (local `uvx`, zero auth)
- Vercel Agent Skills (integrated reference rules)
- Playwright MCP (`npx -y @playwright/mcp@0.0.88`)
- Chrome DevTools MCP (`npx -y chrome-devtools-mcp@1.17.0`)
- DevForge Fast Execution Engine (native)
