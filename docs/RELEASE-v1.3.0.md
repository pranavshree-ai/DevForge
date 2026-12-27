# Release Notes — DevForge v1.3.0 (Zero-Configuration Release)

**Release Date**: 2026-12-27  
**Goal**: Install once and build immediately with zero mandatory external OAuth logins, API keys, OmniRoute, or background services.

## What Changed in v1.3.0

1. **Capability-Based Tiers & Automatic Non-Blocking Fallbacks**:
   - Every integration in `references/tool-registry.json` (`schemaVersion: 1.3.0`) is classified into one of 5 explicit tiers: `local-operational`, `public-operational`, `optional-auth`, `unavailable-fallback`, or `unsupported`.
   - `scripts/router.py` adds `resolve_fallbacks(...)` returning `activeTools`, `fallbacks`, and `authBlocked: False`.
   - Verified automatic fallbacks:
     - **Figma** → Local design exports, HTML, screenshots, and Stitch assets
     - **21st.dev** → shadcn MCP and local reusable components
     - **GitHub MCP** → Native `git` CLI for local repository operations
     - **Supabase** → Local PostgreSQL or SQLite with parameterized database adapters
     - **Vercel MCP** *(excluded from required)* → Local production builds & deployment configuration (**Vercel Agent Skills** preserved independently!)
     - **Sentry** → Structured logging and local error monitoring
     - **Serena** → Native file search and symbol navigation
     - **Context7** → Official public documentation or local type definitions
2. **True Zero-Config One-Command Install**:
   - Default `-Profile core` registers only zero-auth integrations (`context7` public, `playwright` local).
   - **Never** installs OmniRoute, **never** enables persistent background tasks, and **never** requests OAuth/API keys during core development.
3. **Doctor Tier Reporting**:
   - `scripts/mcp_health.py` prints operational tier and active fallback strategy clearly instead of nagging for optional auth.
4. **Updated Rules (`SKILL.md`, `AGENTS.md`, `CLAUDE.md.snippet`)**:
   - Explicitly prohibit blocking development or repeatedly requesting authentication for unavailable optional tools.

## Verified Zero-Config Results

- `test_router.py`: **24/24 passed** (including zero-auth fallback routing, unavailable runtime fallback, `vercel-mcp` optional, `vercel-agent-skills` required, capability tier validation).
- Clean isolated installation (`-Profile core -HomeOverride`) verified with zero optional credentials, zero OmniRoute/scheduled-task creation, and full lifecycle preservation/uninstall.
- Clean isolated zero-config full-stack app smoke test verified (frontend UI + backend API + local SQLite persistence + security headers + production build + real Playwright browser verification, zero optional MCP auth!).
- Secret & personal-path scan: **0 secrets**, **0 personal paths**.

## Known Limitations

- Optional auth-dependent remote MCPs (Figma, 21st.dev, GitHub, Supabase, Sentry, Vercel MCP) remain unverified against live authenticated user accounts until signed in by the user.
- Live Claude Code A/B LLM benchmarks remain unexecuted until an upstream provider/model is configured.
- macOS/Linux bash scripts were not executed on this Windows host.
