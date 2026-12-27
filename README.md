# DevForge — Universal Autonomous Development Skill (`v1.2.0`)

**DevForge** is a single, unified, installable orchestration skill that upgrades **Google Antigravity** and **Anthropic Claude Code** with zero-overhead fast execution, selective routing across verified capabilities, domain-appropriate UI/UX standards, live browser visual verification, OWASP-aligned security gates, and production engineering workflows.

> **Status (`v1.2.0` Frozen Release)**: **9 / 14** required capabilities are live-verified operational (**Vercel MCP** is excluded from the required set; **Vercel Agent Skills** remain active independently). **5** remote MCP integrations are optional and authentication-dependent. Unavailable integrations never block development.

## Architecture

```text
User Prompt (Antigravity or Claude Code)
   │
   ▼
Minimal Routing Rule (AGENTS.md / CLAUDE.md marker block)
   │
   ▼
Primary SKILL.md (single concise entrypoint — progressive disclosure)
   │
   ├──► Execution Modes: FAST (default) | BUILD | PRODUCTION
   ├──► Zero-overhead inline routing (no mandatory subprocess on trivial edits)
   ├──► Hardened PreToolUse Safety Gate (scripts/safety_guard.py)
   └──► Optional External MCP / Skill Layer (lazy invocation, read-only defaults)
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

## Supported Integrations

### Operational Required Capabilities (9 / 14 — Live Verified)

| # | Integration | Type | Status | Notes |
| ---: | :--- | :--- | :--- | :--- |
| 1 | UI/UX Pro Max Skill | skill-reference | **Operational** | Distilled into `references/design-intelligence.md` (MIT) |
| 2 | Anthropic Frontend Design Skill | skill-reference | **Operational** | Distilled into `references/design-intelligence.md` (Apache-2.0) |
| 4 | shadcn MCP | mcp-server | **Operational** | `shadcn@4.24.1` (7 tools live-verified, MIT) |
| 6 | Context7 MCP | mcp-server | **Operational** | `@upstash/context7-mcp@4.9.15` (2 tools live-verified, MIT) |
| 7 | Serena MCP | mcp-server | **Operational** | `serena-agent v2.1.1.dev0` pinned `@15c49a362957deeb31adacabe482ec1e32b1667c` (29 tools, LSP verified) |
| 8 | Vercel Agent Skills | skill-reference | **Operational** | Distilled into `references/frontend-standards.md` (MIT) — independent of Vercel MCP |
| 10 | Playwright MCP | mcp-server | **Operational** | `@playwright/mcp@0.0.88` (25 tools live-verified, Apache-2.0) |
| 11 | Chrome DevTools MCP | mcp-server | **Operational** | `chrome-devtools-mcp@1.17.0` (38 tools live-verified, BSD-3-Clause) |
| 15 | DevForge Fast Execution Engine | native-engine | **Operational** | Built-in zero-dependency engine (MIT) |

### Optional Auth-Dependent Integrations (5)

Unavailable or unauthenticated servers **never** delay or block unrelated development tasks.

| # | Integration | Endpoint / Auth | Read-Only Default |
| ---: | :--- | :--- | :--- |
| 3 | Figma MCP | `https://mcp.figma.com/mcp` (OAuth 2.1) | Yes |
| 5 | 21st.dev MCP | `https://21st.dev/api/mcp` (`@21st-dev/cli` login / `TWENTY_FIRST_API_KEY`) | Yes |
| 9 | GitHub MCP | `https://api.githubcopilot.com/mcp/readonly` (OAuth / PAT) | Yes (`/readonly`) |
| 12 | Supabase MCP | `https://mcp.supabase.com/mcp?read_only=true&features=docs,database,debugging` | Yes (`read_only=true`) |
| 14 | Sentry MCP | `https://mcp.sentry.dev/mcp` (OAuth / token) | Yes |

### Excluded from Required Set

- **Vercel MCP (#13)**: Excluded from the required operational integrations for `v1.2.0` (template retained as optional only). **Vercel Agent Skills (#8)** work independently and remain active.

## Quick Start

### Windows (PowerShell 5.1+)

```powershell
# Preview changes without modifying any file
.\scripts\install.ps1 -Target both -Profile core -DryRun

# Install core profile (context7 + playwright) with hardened safety hooks
.\scripts\install.ps1 -Target both -Profile core -IncludeHooks

# Install full profile (merges configs, backs up existing files, preserves user MCP servers)
.\scripts\install.ps1 -Target both -Profile full -IncludeHooks

# Check live health of all integrations
.\scripts\doctor.ps1 -Network

# Safe update / rollback / uninstall
.\scripts\update.ps1 -Target both -Profile core
.\scripts\uninstall.ps1
```

### macOS / Linux

```bash
chmod +x scripts/install.sh scripts/doctor.sh
./scripts/install.sh --dry-run
./scripts/install.sh --target both --profile core
./scripts/doctor.sh
```

> **Note for Serena MCP on another machine**: Install pinned Serena via `uv tool install --from git+https://github.com/oraios/serena@15c49a362957deeb31adacabe482ec1e32b1667c serena-agent`, then run `serena init -b LSP`. Add `.serena/project.yml` in a repo only when you want full LSP symbol/reference indexing.

## Usage Examples

DevForge activates automatically via its global routing rule — no `/devforge` prefix required:

- `"Change the primary button color to emerald"` → **FAST** mode (minimal targeted edit, narrow CSS/visual check, zero external MCP overhead).
- `"Build a responsive SaaS dashboard with filtering and modal alerts"` → **BUILD** mode (design intelligence, accessibility, Playwright visual verification across desktop & mobile).
- `"Add session authentication with RBAC and tenant scoping"` → **PRODUCTION** mode (OWASP security controls, `scrypt`/parameterized queries, strict headers, comprehensive tests, explicit approval before live deploys).
- `/devforge` remains available as an optional explicit override.

## Authentication Requirements

DevForge **never** stores API keys or tokens in `SKILL.md`, committed configs, logs, or docs. See [docs/AUTHENTICATION.md](docs/AUTHENTICATION.md) for optional OAuth/env setup for Figma, 21st.dev, GitHub, Supabase, and Sentry.

## Verified Capabilities vs Unverified Claims

- **Verified**: Structure/registry/secret hygiene (`21/21` unit tests), sandboxed install/update/uninstall lifecycle, live stdio tool invocation for all 5 non-auth MCP servers (including Serena Python LSP), Antigravity automatic `<user_rules>` injection, 3 UI/UX visual benchmarks (`PulseOps`, `Meridian Review`, `Kanso Goods`) with `0` console errors and `0` horizontal overflow at `1440×900` and `390×844`, and isolated full-stack auth/RBAC/SQLi/header tests (`4/4`).
- **Not yet verified / Known limitations**:
  - **Live Claude Code A/B LLM Benchmarks**: Not executed (zero fabricated numbers). Pending user configuration of an upstream provider + `provider/model` ID inside OmniRoute (`http://127.0.0.1:20128`) and `~/.claude/settings.json`.
  - **Optional Remote MCP Auth**: Figma, 21st.dev, GitHub, Supabase, and Sentry authenticated tool calls remain unverified until signed in.
  - **macOS/Linux shell scripts**: Not executed on this Windows host.
  - **OmniRoute Windows startup helper**: `scripts/start-omniroute-loopback.ps1` and `scripts/enable-omniroute-startup.ps1` are optional loopback-only helpers requiring Node.js `>= 22.22.2` (tested with `v22.24.0`).

## Documentation

- [Release Notes v1.2.0](docs/RELEASE-v1.2.0.md)
- [Installation Guide](docs/INSTALLATION.md)
- [Authentication Guide](docs/AUTHENTICATION.md)
- [Compatibility Matrix](docs/COMPATIBILITY.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Integration Status](reports/INTEGRATION-STATUS.md)
- [Acceptance Report (v1.2.0)](reports/ACCEPTANCE-REPORT-v1.2.0.md)
- [Third-Party Notices](THIRD_PARTY_NOTICES.md)

## License

MIT — see [LICENSE](LICENSE). External integrations retain their own licenses listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
