# Changelog

All notable changes to DevForge will be documented in this file.

## [1.3.0] - 2026-12-27 *(Zero-Configuration Universal Release)*

### Added
- **Capability-based classification** across all 15 integrations (`local-operational`, `public-operational`, `optional-auth`, `unavailable-fallback`, `unsupported`) in `references/tool-registry.json` (`schemaVersion: 1.3.0`).
- **Automatic non-blocking fallback resolution** (`resolve_fallbacks`) in `scripts/router.py` covering Figma, 21st.dev, GitHub MCP, Supabase, Vercel MCP, Sentry, Serena, and Context7.
- **v1.3.0 release notes** (`docs/RELEASE-v1.3.0.md`) and zero-config isolated smoke tests.

### Changed
- **Zero-config rules & installer (`v1.3.0`)**: Updated `SKILL.md`, `AGENTS.md`, `CLAUDE.md.snippet`, `scripts/install.ps1`, and `scripts/mcp_health.py` so fresh developers start building immediately with zero mandatory OAuth, API keys, OmniRoute, or background services.
- **Never nag for optional auth**: Explicitly prohibited repeatedly requesting authentication for unavailable optional tools.

## [1.2.0] - 2026-12-27 *(Frozen Release)*

### Changed
- **Release freeze & GitHub publication prep**: Excluded **Vercel MCP** from required operational integrations (retained as optional only; **Vercel Agent Skills** preserved independently). Marked Figma, 21st.dev, GitHub MCP, Supabase, and Sentry as optional auth-dependent integrations.
- **Zero-overhead Fast Execution rules**: Explicitly eliminated mandatory `router.py` subprocess calls, full-repo scans, repeated doc lookups, full test suites for minor styling edits, and redundant narration in `SKILL.md`, `AGENTS.md`, and `CLAUDE.md.snippet`.
- **Serena MCP pinned & verified**: Pinned Serena to verified commit `15c49a362957deeb31adacabe482ec1e32b1667c` (`serena-agent v2.1.1.dev0`, Python LSP verified) with `--headless --agent-interface tools --project-from-cwd`.
- **OmniRoute loopback helpers**: Added optional user-level Windows startup helpers (`scripts/start-omniroute-loopback.ps1`, `scripts/enable-omniroute-startup.ps1`) bound strictly to `127.0.0.1:20128`.
- **Release hygiene**: Added `.gitignore`, `THIRD_PARTY_NOTICES.md`, `docs/RELEASE-v1.2.0.md`, updated `README.md`, and scrubbed personal paths from reports.

## [1.1.0] - 2026-12-19

### Changed
- **Hardened `scripts/safety_guard.py`**: Eliminated fail-open behavior on malformed, empty, non-object, or incomplete `PreToolUse` payloads (now returns `ask`). Added `deny` tier for catastrophic root/disk wipes and expanded `ask` patterns for destructive SQL (`DELETE` without `WHERE`), Windows `Remove-Item`/`del`, Terraform, Kubernetes, AWS S3, Docker prune, and secret exfiltration.
- **Upgraded 21st.dev MCP integration**: Switched from legacy `@21st-dev/magic@0.2.3` compatibility proxy to the current official Streamable HTTP endpoint (`https://21st.dev/api/mcp`) and `@21st-dev/cli@1.19.12` (MIT).
- **Updated `scripts/mcp_health.py` & `scripts/install.ps1`**: Added `21st` alias detection, absolute Windows-safe hook command paths, and v1.1.0 manifest tracking.
- **Added `scripts/verify_mcp_live.py`**: Performs real JSON-RPC `initialize` → `tools/list` → safe `tools/call` verification on stdio MCP servers.

## [1.0.0] - 2026-12-19

### Added
- Unified single-entrypoint skill (`SKILL.md`) with progressive disclosure across 9 focused reference modules.
- Complete 15-integration capability registry (`references/tool-registry.json`) verified against official sources, transports, licenses, and npm versions as of 2026-12-19.
- Native **DevForge Fast Execution Engine** (`references/fast-execution.md`) with FAST (default), BUILD, and PRODUCTION modes.
- Deterministic task classifier & minimal tool router (`scripts/router.py`).
- Live MCP stdio/HTTP health probe (`scripts/mcp_health.py`).
- Safe, idempotent, backup-and-merge installers and lifecycle scripts: `install.ps1`, `install.sh`, `doctor.ps1`, `doctor.sh`, `update.ps1`, `uninstall.ps1`.
- Native **Google Antigravity** integration (`integrations/antigravity/`) matching `~/.gemini/config/` skill, rule, hook, and `mcp_config.json` specs.
- Native **Anthropic Claude Code** integration (`integrations/claude-code/`) matching `~/.claude/skills/`, `CLAUDE.md`, `settings.json` hooks, and `claude mcp` specs.
- Documentation suite: `INSTALLATION.md`, `AUTHENTICATION.md`, `COMPATIBILITY.md`, `TROUBLESHOOTING.md`, `ARCHITECTURE.md`.
- Verification tests (installation, routing, security hygiene) and reproducible 10-task benchmark harness (`tests/benchmarks/`).
