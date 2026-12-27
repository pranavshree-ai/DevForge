# Integration Status Report (v1.1.0 — Live Verified)

Updated **2026-12-19** after global installation, `uv 0.14.0` setup, `doctor.ps1 -Network`, and real stdio MCP `initialize` → `tools/list` → `tools/call` verification.

| # | Integration | Global Config | Status | Evidence |
| ---: | :--- | :--- | :--- | :--- |
| 1 | UI/UX Pro Max Skill | Built-in | **Operational** | `references/design-intelligence.md` |
| 2 | Anthropic Frontend Design Skill | Built-in | **Operational** | `references/design-intelligence.md` |
| 3 | Figma MCP | `AGY, CC` | **Authentication required** | `https://mcp.figma.com/mcp` HTTP 405 (live; OAuth required) |
| 4 | shadcn MCP | `AGY, CC` | **Operational** | `shadcn 1.0.0`, 7 tools, `get_project_registries` OK (`118.56s` cold) |
| 5 | 21st.dev MCP *(formerly Magic)* | `AGY, CC` | **Authentication required** | `https://21st.dev/api/mcp` HTTP 405 (live; `@21st-dev/cli` login/key required) |
| 6 | Context7 MCP | `AGY, CC` | **Operational** | `Context7 4.9.15`, 2 tools, `resolve-library-id("react")` OK (`16.24s`) |
| 7 | Serena MCP | `AGY, CC` | **Operational** | `Serena 2.1.1.dev0` pinned `@15c49a36...`, 29 tools, live LSP `get_symbols_overview` / `find_symbol` / `find_referencing_symbols` / `search_for_pattern` OK |
| 8 | Vercel Agent Skills | Built-in | **Operational** | `references/frontend-standards.md` |
| 9 | GitHub MCP | `AGY, CC` | **Authentication required** | `api.githubcopilot.com/mcp/readonly` HTTP 401 (live; OAuth/PAT required) |
| 10 | Playwright MCP | `AGY, CC` | **Operational** | `Playwright 1.67.0-alpha-2026-12-17`, 25 tools, live dashboard test + screenshots OK |
| 11 | Chrome DevTools MCP | `AGY, CC` | **Operational** | `chrome_devtools 1.17.0`, 38 tools, `list_pages` OK (`22.35s`) |
| 12 | Supabase MCP | `AGY, CC` | **Authentication required** | `mcp.supabase.com/mcp?read_only=true...` HTTP 401 (live; read-only default) |
| 13 | Vercel MCP | Optional | **Excluded from required set** | Retained as optional template only; **Vercel Agent Skills (#8)** remain Operational |
| 14 | Sentry MCP | `AGY, CC` | **Authentication required** | `https://mcp.sentry.dev/mcp` HTTP 401 (live; OAuth/token required) |
| 15 | DevForge Fast Execution Engine | Built-in | **Operational** | Native engine, 0 external deps |

See full details in [ACCEPTANCE-REPORT.md](ACCEPTANCE-REPORT.md).
