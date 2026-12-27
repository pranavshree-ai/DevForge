# DevForge — Zero-Configuration Universal Development Skill (`v1.3.0`)

Install once and build immediately with **Google Antigravity** or **Anthropic Claude Code** — **zero** mandatory external OAuth logins, **zero** API keys, **zero** OmniRoute requirement, and **zero** persistent background services.

> **One-command zero-config install (Windows PowerShell):**
> ```powershell
> .\scripts\install.ps1 -Target both -Profile core -IncludeHooks -NonInteractive
> ```
> **macOS / Linux:**
> ```bash
> chmod +x scripts/install.sh scripts/doctor.sh && ./scripts/install.sh --target both --profile core
> ```

## Capability Tiers & Automatic Fallbacks

DevForge automatically selects the best available, authorized tool and **never blocks or repeatedly asks for login** on optional unauthenticated MCPs.

### Operational Without Authentication (9)

| # | Integration | Capability Tier | Live Status | Automatic Fallback |
| ---: | :--- | :--- | :--- | :--- |
| 1 | UI/UX Pro Max Skill | **Local and operational** | Operational | Built-in `references/design-intelligence.md` |
| 2 | Anthropic Frontend Design Skill | **Local and operational** | Operational | Built-in anti-slop checklist |
| 4 | shadcn MCP | **Local and operational** | Operational (`7` tools) | Local reusable components / `npx shadcn@latest` |
| 6 | Context7 MCP | **Public and operational** | Operational (`2` tools) | Official public documentation / local types |
| 7 | Serena MCP | **Local and operational** | Operational (`29` tools, LSP) | Native file search and symbol navigation |
| 8 | Vercel Agent Skills | **Local and operational** | Operational | Built-in `references/frontend-standards.md` |
| 10 | Playwright MCP | **Local and operational** | Operational (`25` tools) | Native host browser tool / CLI test runner |
| 11 | Chrome DevTools MCP | **Local and operational** | Operational (`38` tools) | Playwright MCP / native host browser |
| 15 | DevForge Fast Execution Engine | **Local and operational** | Operational | Always available (native) |

### Optional Auth-Dependent Capabilities (With Automatic Local Fallbacks)

| # | Integration | Capability Tier | Required? | Automatic Local / Public Fallback |
| ---: | :--- | :--- | :--- | :--- |
| 3 | Figma MCP | **Optional authentication required** | No | Local design exports, HTML, screenshots, and Stitch assets |
| 5 | 21st.dev MCP | **Optional authentication required** | No | shadcn MCP and local reusable components |
| 9 | GitHub MCP | **Optional authentication required** | No | Native `git` CLI for local repository operations |
| 12 | Supabase MCP | **Optional authentication required** | No | Local PostgreSQL or SQLite with parameterized adapters |
| 13 | Vercel MCP | **Optional authentication required** *(excluded from required)* | No | Local production builds and deployment config *(Vercel Agent Skills stay active)* |
| 14 | Sentry MCP | **Optional authentication required** | No | Structured logging and local error monitoring |

## Architecture

- **Single unified `SKILL.md`** with progressive disclosure (`references/`).
- **Automatic global activation** via minimal `rules/AGENTS.md` (Antigravity) and marker-delimited `CLAUDE.md` snippet (Claude Code).
- **Three execution modes**: `FAST` *(default, zero overhead)*, `BUILD`, `PRODUCTION`.
- **Hardened `PreToolUse` safety gate** (`scripts/safety_guard.py`): prompts `ask` on malformed/destructive/prod payloads, `deny` on catastrophic root/disk wipes.
- **No mandatory OmniRoute or background services**: `scripts/start-omniroute-loopback.ps1` and `scripts/enable-omniroute-startup.ps1` are strictly optional manual utilities.

## Usage Examples

No `/devforge` command needed — just ask naturally:

- `"Change the primary button color to emerald"` → **FAST** mode (direct edit, zero external MCP calls).
- `"Build a responsive SaaS dashboard with filters and modal alerts"` → **BUILD** mode (design intelligence + Playwright visual verification).
- `"Add session auth with RBAC and tenant scoping"` → **PRODUCTION** mode (OWASP checks + SQLite/Postgres parameterized queries + tests + approval gate).

## Verification & Known Limitations

- **Verified**: `test_router.py` (**24/24**), sandboxed `test_install_lifecycle.ps1` (**zero-config install/update/uninstall**), isolated zero-config full-stack app (UI + API + SQLite persistence + security headers + Playwright visual check), 3 UI/UX benchmarks (`PulseOps`, `Meridian Review`, `Kanso Goods`), secret/personal-path scan (**0 / 0**).
- **Not yet verified**: Authenticated calls against optional remote MCPs (no credentials required/supplied), live Claude Code A/B LLM benchmarks (pending user upstream provider/model), and macOS/Linux bash scripts (Windows host).

## Docs & License

- [Release Notes v1.3.0](docs/RELEASE-v1.3.0.md) | [Release Notes v1.2.0](docs/RELEASE-v1.2.0.md)
- [Installation](docs/INSTALLATION.md) | [Authentication](docs/AUTHENTICATION.md) | [Compatibility](docs/COMPATIBILITY.md) | [Troubleshooting](docs/TROUBLESHOOTING.md) | [Architecture](docs/ARCHITECTURE.md)
- [Integration Status](reports/INTEGRATION-STATUS.md) | [Third-Party Notices](THIRD_PARTY_NOTICES.md)
- Licensed under **MIT** ([LICENSE](LICENSE)). External integrations retain their own licenses.
