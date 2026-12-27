# Release Notes — DevForge v1.2.0

**Release Date**: 2026-12-27  
**Status**: Frozen release — moving to real-world product testing.

## Highlights

- **Single unified skill** (`SKILL.md`) with progressive disclosure across 9 domain references — works natively in **Google Antigravity** and **Anthropic Claude Code**.
- **9 / 14 Required Operational Integrations Live-Verified** (Vercel MCP is excluded from the required operational set; **Vercel Agent Skills** remain active independently):
  - Native / Distilled: UI/UX Pro Max, Anthropic Frontend Design, Vercel Agent Skills, DevForge Fast Execution Engine
  - Live MCP Verified: Context7 (`4.9.15`), shadcn (`1.0.0`), Playwright (`1.67.0-alpha-2026-12-17`), Chrome DevTools (`1.17.0`), Serena (`2.1.1.dev0` pinned `@15c49a362957deeb31adacabe482ec1e32b1667c`, Python LSP verified)
- **5 Optional Auth-Dependent Integrations**: Figma, 21st.dev, GitHub MCP (read-only default), Supabase (read-only default), Sentry — unavailable/unauthenticated integrations never block development.
- **Zero-Overhead Fast Execution Rules**: No mandatory `router.py` subprocess, full-repo scans, repeated doc fetches, or full test suites for trivial styling edits.
- **Hardened `PreToolUse` Safety Guard**: Eliminated fail-open behavior on malformed/empty payloads (`ask`), added `deny` tier for catastrophic root/disk wipes, verified for both Antigravity and Claude Code.
- **OmniRoute Loopback Helpers**: Optional user-level Windows startup scripts (`start-omniroute-loopback.ps1`, `enable-omniroute-startup.ps1`) bound strictly to `127.0.0.1:20128` using Node.js `v22.24.0+`.

## Verified Capabilities vs Unverified Performance Claims

- **Verified**:
  - `test_router.py`: `21/21` passing (registry, single `SKILL.md`, secret scan, routing, hardened safety guard).
  - `test_install_lifecycle.ps1`: Sandboxed DryRun, backups, merge preserving pre-existing tools/skills, idempotency, clean uninstall.
  - Real Playwright MCP UI/UX visual & interactive verification across 3 distinct interfaces (`PulseOps`, `Meridian Review`, `Kanso Goods`) at `1440×900` and `390×844` (`0` console errors, `0` horizontal overflow).
  - Isolated full-stack production engineering tests (`4/4`: auth, `scrypt` password hashing, `HttpOnly; SameSite=Strict`, RBAC, cross-tenant IDOR, parameterized SQLi defense, security headers).
  - Antigravity automatic rule discovery verified live via `<user_rules>` injection.
- **Unverified / Pending**:
  - **Live A/B LLM Coding Benchmarks** (with vs without DevForge): **Not executed / not fabricated.** Pending user configuration of an upstream provider and `provider/model` ID inside OmniRoute (`http://127.0.0.1:20128`) and `~/.claude/settings.json`.
  - **5 Optional Remote MCP Authenticated Tool Calls**: Pending optional user sign-in (`figma`, `21st`, `github`, `supabase`, `sentry`).
  - **macOS/Linux Bash Scripts** (`install.sh`, `doctor.sh`): Not executed on Windows host.

## Release Artifacts

- `devforge-1.2.0.zip`
- `devforge-1.2.0.zip.sha256`
