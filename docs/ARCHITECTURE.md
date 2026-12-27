# Architecture

DevForge is designed around **one unified skill**, **progressive disclosure**, **smallest-sufficient tool routing**, and **least-privilege safety**.

```text
User Prompt (Antigravity or Claude Code)
   │
   ▼
Minimal Routing Rule (AGENTS.md / CLAUDE.md marker block)
   │
   ▼
Primary SKILL.md (concise entrypoint — always tiny in context)
   │
   ├──► Execution Mode Selector: FAST (default) | BUILD | PRODUCTION
   │
   ├──► scripts/router.py (14-category classifier over references/tool-registry.json)
   │       ├── Loads ONLY relevant references/*.md
   │       └── Picks smallest sufficient tool subset (prefers native tools)
   │
   ├──► Optional PreToolUse Safety Gate (scripts/safety_guard.py)
   │       └── Prompts user confirmation on destructive/prod commands
   │
   └──► External MCP / Skill Layer (read-only defaults, graceful fallback)
           ├── Design: UI/UX Pro Max, Anthropic Frontend Design, Figma, shadcn, 21st.dev Magic
           ├── Coding: Context7, Serena, Vercel Agent Skills, GitHub
           ├── Testing: Playwright, Chrome DevTools
           └── Infra: Supabase, Vercel, Sentry
```

## Key Architectural Decisions

1. **Single SKILL.md**: External skills (UI/UX Pro Max, Anthropic Frontend Design, Vercel Agent Skills) are distilled into focused `references/*.md` files so agents never load conflicting duplicate `SKILL.md` files.
2. **Configuration Profiles Instead of Fake Dynamic MCP**: Neither Antigravity nor Claude Code currently supports per-turn dynamic MCP server hot-loading. DevForge honestly implements profiles (`core`, `design`, `testing`, `infra`, `full`) and lazy invocation of configured tools.
3. **Manifest-Tracked Idempotent Install**: `~/.devforge/install-manifest.json` records exactly which MCP keys, hooks, and paths DevForge added so `uninstall.ps1` never deletes pre-existing user servers or skills.
4. **Honest Diagnostics**: `scripts/mcp_health.py` performs real HTTP reachability and stdio JSON-RPC `initialize` probes instead of treating config presence as operational health.
