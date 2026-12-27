# Third-Party Notices & Licenses

DevForge itself is licensed under the **MIT License** (see [LICENSE](LICENSE)).

External tools, skills, and MCP servers integrated or referenced by DevForge remain the property of their respective authors and retain their own licenses:

| Integration | Source | License |
| :--- | :--- | :--- |
| UI/UX Pro Max Skill | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | MIT |
| Anthropic Frontend Design Skill | https://github.com/anthropics/skills (`skills/frontend-design`) | Apache-2.0 *(document skills excluded)* |
| Figma MCP | https://developers.figma.com/docs/figma-mcp-server/ | Proprietary (Figma Terms of Service) |
| shadcn / shadcn MCP | https://ui.shadcn.com/docs/mcp | MIT |
| 21st.dev MCP / `@21st-dev/cli` | https://github.com/21st-dev/magic-mcp | MIT (`@21st-dev/cli`); ISC (legacy `@21st-dev/magic`) |
| Context7 MCP (`@upstash/context7-mcp`) | https://github.com/upstash/context7 | MIT |
| Serena MCP (`oraios/serena`) | https://github.com/oraios/serena | GPL-3.0-or-later (`SolidLSP` component: MIT) |
| Vercel Agent Skills | https://github.com/vercel-labs/agent-skills | MIT |
| GitHub MCP (`github/github-mcp-server`) | https://github.com/github/github-mcp-server | MIT |
| Playwright MCP (`@playwright/mcp`) | https://github.com/microsoft/playwright-mcp | Apache-2.0 |
| Chrome DevTools MCP (`chrome-devtools-mcp`) | https://github.com/ChromeDevTools/chrome-devtools-mcp | BSD-3-Clause *(verified npm metadata for 1.17.0)* |
| Supabase MCP (`@supabase/mcp-server-supabase`) | https://supabase.com/docs/guides/ai-tools | Apache-2.0 |
| Vercel MCP | https://vercel.com/docs/mcp | Proprietary (Vercel Terms of Service) — *excluded from required set* |
| Sentry MCP (`@sentry/mcp-server`) | https://docs.sentry.io/ | FSL-1.1-ALv2 *(converts to Apache-2.0 after 2 years)* |

Note: DevForge does **not** vendor GPL-3.0 Serena source code or proprietary third-party code inside this repository. Serena is installed separately by the user via `uv tool install`.
