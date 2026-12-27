# Tool Routing & Capability Selection

Use `scripts/router.py` (or the matrix below) to classify the user's request into the applicable task categories and pick the **smallest sufficient** set of tools.

## State Distinction (Always Report Accurately)

Never blur these four states:

1. **Configured**: Entry exists in agent config (`mcp_config.json`, `.mcp.json`, or `claude mcp list`).
2. **Available**: Runtime binary/package exists or remote endpoint responds.
3. **Authenticated**: OAuth session or environment token accepted by the server.
4. **Invoked**: Tool was actually called during this task.

## Selection Principles

- Always prefer **native host tools** (file read/edit, ripgrep, shell, built-in browser subagent) when they can finish the task faster with less context overhead.
- Never call all MCP servers for a single request.
- Treat `context7-mcp`, `serena-mcp`, `playwright-mcp`, and `chrome-devtools-mcp` as **on-demand** capabilities invoked only when their category applies.
- When host agents do **not** support dynamic per-turn MCP hot-loading (both Antigravity and Claude Code load configured MCP servers at session/plugin startup), use **configuration profiles** (`core`, `design`, `testing`, `infra`, `full`) rather than loading heavy unused servers everywhere.

## 14-Category Routing Matrix

| Task Category | Default Mode | Primary Tools (Smallest Sufficient) | Optional / Conditional |
| :--- | :--- | :--- | :--- |
| Small code change | FAST | Native engine + native search/edit | `serena-mcp` (large multi-file symbol) |
| Bug fix | FAST | Native engine + focused test | `context7-mcp` (API bug), `playwright-mcp` / `chrome-devtools-mcp` (UI/console), `sentry-mcp` (prod trace) |
| UI redesign | BUILD | Design intelligence + native edit + `playwright-mcp` | `figma-mcp` (Figma link), `shadcn-mcp` (`components.json`), `magic-21st-mcp` (optional) |
| New frontend feature | BUILD | Design intelligence + frontend standards + `playwright-mcp` | `shadcn-mcp`, `context7-mcp`, `vercel-agent-skills` |
| New backend feature | BUILD | Native engine + backend standards + focused tests | `context7-mcp`, `supabase-mcp` (if Supabase) |
| Full-stack feature | BUILD | Native engine + design/backend standards + `playwright-mcp` | `context7-mcp`, `supabase-mcp`, `shadcn-mcp` |
| Database operation | PRODUCTION | Backend/security standards + `supabase-mcp` (read-only first) | Approval gate for writes/migrations |
| Architecture change | BUILD / PRODUCTION | Native engine + `serena-mcp` | `context7-mcp`, `github-mcp` |
| Performance optimization | BUILD | Vercel Agent Skills + `chrome-devtools-mcp` | `serena-mcp`, `vercel-mcp` |
| Security issue | PRODUCTION | Security standards + native audit + `context7-mcp` | `github-mcp`, `supabase-mcp` |
| Testing | FAST / BUILD | Native test runner / `playwright-mcp` | `chrome-devtools-mcp` |
| SEO | FAST / BUILD | Frontend standards + `chrome-devtools-mcp` | `vercel-agent-skills` |
| Deployment | PRODUCTION | Production checklist + approval gate | `vercel-mcp`, `github-mcp` |
| Production incident | PRODUCTION | `sentry-mcp` + `vercel-mcp` + `chrome-devtools-mcp` | `github-mcp`, `supabase-mcp` |

## Mode Escalation Rules

If a task matches multiple categories, pick the **highest-risk mode**: `PRODUCTION > BUILD > FAST`. Any touch to auth, payments, DB migrations, secrets, multi-tenant isolation, or production infra **automatically escalates to PRODUCTION**.
