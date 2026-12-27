# DevForge v1.1.0 — Global Installation & Live Acceptance Report

**Date**: 2026-12-19  
**Workspace**: `E:\personal\DevForge`  
**Isolated Acceptance App**: `%TEMP%\devforge-acceptance\agy-run` (DGBrain, GRGPT, and production projects were **not** touched)  
**Package Archive**: `E:\personal\DevForge\devforge-1.1.0.zip`

---

## 1. Global Installation Status & Paths

### Google Antigravity — **Installed & Active (Next Session Loads New MCPs)**
- Plugin manifest: `%USERPROFILE%\.gemini\config\plugins\devforge\plugin.json`
- Unified skill: `%USERPROFILE%\.gemini\config\plugins\devforge\skills\devforge\SKILL.md`
- Minimal always-on routing rule: `%USERPROFILE%\.gemini\config\plugins\devforge\rules\AGENTS.md`
- Hardened `PreToolUse` safety hook (plugin root): `%USERPROFILE%\.gemini\config\plugins\devforge\hooks.json`
- Global MCP config: `%USERPROFILE%\.gemini\config\mcp_config.json`  
  Registered keys: `StitchMCP` *(preserved untouched)*, `context7`, `playwright`, `shadcn`, `figma`, `21st`, `chrome-devtools`, `github`, `supabase`, `vercel`, `sentry`, `serena`
- SwiftCode overlap resolution: Set `"plugins": { "swiftcode": { "enabled": false } }` in `%USERPROFILE%\.gemini\config\config.json` — **all SwiftCode files remain intact on disk**.

### Anthropic Claude Code (`2.1.325`) — **Installed**
- Unified skill: `%USERPROFILE%\.claude\skills\devforge\SKILL.md`
- Routing rule marker block: `%USERPROFILE%\.claude\CLAUDE.md` (Ruflo preserved; SwiftCode always-on block replaced with non-destructive comment noting `/swiftcode*` skills remain in `~/.claude/skills/`)
- Hardened `PreToolUse` safety hook: `%USERPROFILE%\.claude\settings.json` (`model` and `theme` preserved)
- Global MCP config: `%USERPROFILE%\.claude.json`  
  Registered keys: `context7`, `playwright`, `shadcn`, `figma`, `21st`, `chrome-devtools`, `github`, `supabase`, `vercel`, `sentry`, `serena`
- Install manifest: `%USERPROFILE%\.devforge\install-manifest.json`

---

## 2. Dependencies Resolved

| Runtime | Status | Location / Version |
| :--- | :--- | :--- |
| `node` / `npm` / `npx` | OK | `v22.14.0` |
| `python` | OK | `Python 3.12.3` |
| `uv` / `uvx` | **Installed in this session** | `uv 0.14.0` (`%USERPROFILE%\AppData\Roaming\Python\Python312\Scripts`, added to User `PATH`) |
| `git` | OK | `2.52.0.windows.1` |
| `claude` | OK | `2.1.325` |
| `docker` | OK | `C:\Program Files\Docker\Docker\resources\bin\docker.exe` |
| Google Chrome | OK | `C:\Program Files\Google\Chrome\Application\chrome.exe` |

---

## 3. All 15 Integration Statuses (No 401/405 Marked Operational)

| # | Integration | Status | Live Verification Evidence |
| ---: | :--- | :--- | :--- |
| 1 | UI/UX Pro Max Skill | **Operational** | Integrated in `references/design-intelligence.md` (no duplicate SKILL.md) |
| 2 | Anthropic Frontend Design Skill | **Operational** | Integrated in `references/design-intelligence.md` |
| 3 | Figma MCP | **Authentication required** | Configured `AGY,CC` (`https://mcp.figma.com/mcp`); HTTP 405 live — requires host OAuth 2.1 login |
| 4 | shadcn MCP | **Operational** | Configured `AGY,CC`; `initialize` OK (`shadcn 1.0.0`), `tools/list` = **7 tools**, real `get_project_registries` succeeded (`isError: false`, `118.56s` cold cache) |
| 5 | 21st.dev MCP *(upgraded from legacy Magic)* | **Authentication required** | Configured `AGY,CC` (`https://21st.dev/api/mcp`, `@21st-dev/cli@1.19.12` MIT); HTTP 405 live — requires `npx @21st-dev/cli login` / API key |
| 6 | Context7 MCP | **Operational** | Configured `AGY,CC`; `initialize` OK (`Context7 4.9.15`), `tools/list` = **2 tools**, real `resolve-library-id` for React returned `/reactjs/react.dev` (`isError: false`, `16.24s`) |
| 7 | Serena MCP | **Failed (timeout on cold install)** | Configured `AGY,CC` with `uvx 0.14.0` installed on User `PATH`; first `uvx --from git+https://github.com/oraios/serena` clone/build exceeded `90s` timeout due to ~35 KB/s network speed. Native search fallback active. |
| 8 | Vercel Agent Skills | **Operational** | Integrated in `references/frontend-standards.md` |
| 9 | GitHub MCP | **Authentication required** | Configured `AGY,CC` (`https://api.githubcopilot.com/mcp/readonly`); HTTP 401 live — requires OAuth/PAT |
| 10 | Playwright MCP | **Operational** | Configured `AGY,CC`; `initialize` OK (`Playwright 1.67.0-alpha-2026-12-17`), `tools/list` = **25 tools**, real `browser_navigate` + live PulseOps verification & screenshots succeeded (`16.41s`) |
| 11 | Chrome DevTools MCP | **Operational** | Configured `AGY,CC`; `initialize` OK (`chrome_devtools 1.17.0`), `tools/list` = **38 tools**, real `list_pages` succeeded (`isError: false`, `22.35s`) |
| 12 | Supabase MCP | **Authentication required** | Configured `AGY,CC` (`https://mcp.supabase.com/mcp?read_only=true&features=docs,database,debugging`); HTTP 401 live — read-only default |
| 13 | Vercel MCP | **Authentication required** | Configured `AGY,CC` (`https://mcp.vercel.com`); HTTP 401 live — requires OAuth 2.1 |
| 14 | Sentry MCP | **Authentication required** | Configured `AGY,CC` (`https://mcp.sentry.dev/mcp`); HTTP 401 live — requires OAuth/token |
| 15 | DevForge Fast Execution Engine | **Operational** | Built-in native engine; 0 external dependencies |

**Summary**: **8/15 Operational** (live verified), **6/15 Authentication required** (live endpoints reachable, waiting on user OAuth/API key), **1/15 Cold-install timeout** (Serena via `uvx`, runtime installed & native fallback active).

---

## 4. Security Verification (v1.1.0 Hardened Safety Guard)

- **Hardened `scripts/safety_guard.py`**: Eliminated fail-open behavior on malformed JSON, empty stdin, non-object payloads, or missing `CommandLine`/`command` fields (now emits `decision: "ask"` / `permissionDecision: "ask"`).
- Added **`deny`** tier for catastrophic root/home/disk wipes (`rm -rf /`, `Format-Volume`, raw `dd` to block devices).
- Expanded **`ask`** tier for `git push --force`, `git reset --hard`, `git clean -fd`, `DROP TABLE/DATABASE`, `TRUNCATE`, unfiltered `DELETE FROM`, destructive Windows `Remove-Item`/`del`, `vercel --prod`, `supabase db push --linked`, `terraform destroy`, `kubectl delete ns`, `aws s3 rm --recursive`, `docker system prune -a`, `curl | sh`, `irm | iex`, and secret exfiltration pipes.
- `test_router.py`: **21/21 passed** (including all hardened guard cases, single `SKILL.md`, 15 unique registry entries, 0 hardcoded secret pattern matches).
- `test_install_lifecycle.ps1`: **All assertions passed** (including `StitchMCP`, existing skills, `CLAUDE.md`, `settings.model`, idempotency, and clean uninstall).
- **Note**: `StitchMCP` in `~/.gemini/config/mcp_config.json` contains a pre-existing API key header; it was preserved untouched and **never** copied into DevForge files, reports, or logs.

---

## 5. Real-World Acceptance Tests (Isolated PulseOps App)

| Test | Scope | Result | Evidence |
| :--- | :--- | :--- | :--- |
| **Test A** | Fast execution (button color `#059669` / `#047857`, `:focus-visible`) | **PASSED** | Scoped CSS token update + focus ring preserved |
| **Test B** | Premium responsive SaaS dashboard (`PulseOps`) | **PASSED** | Built clean enterprise dashboard (no AI gradient slop); real Playwright MCP screenshots captured at `1440×900` (`overflow: false`) and `390×844` (`overflow: false`, mobile drawer tested). Visual inspection caught & fixed: missing favicon (`404` → **0 console errors**), collapsed `.bar-col` latency bars (now visible with emerald peak), and `.mono` wrapping on mobile. |
| **Test C** | Backend API (`POST /api/services` validation, security headers, error handling) | **PASSED** | `201` on valid payload + `X-Content-Type-Options: nosniff` + `X-Frame-Options: DENY` + `Referrer-Policy`; `400` structured errors on invalid input & malformed JSON without leaking internals |
| **Test D** | Controlled React bug (`applyFilterChange` returned `page: undefined`) | **PASSED** | Fixed to return `{ ...prev, query: nextQuery, page: 1 }`; regression test passes |
| **Test E** | Production readiness | **PASSED** | `5/5` Node tests passing (`648 ms`), clean Vite production build (`1.76s`, `152.30 kB` JS / `48.68 kB` gzip, `8.47 kB` CSS / `2.39 kB` gzip), `0` console errors, `0` warnings |

### Screenshots (Captured via Live Playwright MCP)
- Desktop (`1440×900`): `devforge/reports/screenshots/pulseops-desktop-1440.png`
- Mobile (`390×844`): `devforge/reports/screenshots/pulseops-mobile-390.png`

---

## 6. Actual Performance Benchmarks & Honest Limitations

### Deterministic Router Benchmark (`tests/benchmarks/run_benchmark.py`)
- **Mode accuracy**: `10/10`
- **Average primary tools selected**: `2.0 / 15`
- **Total routing time (10 tasks)**: `25.133 ms` *(Note: this measures the Python router only — NOT coding-agent LLM latency.)*

### Live Agent A/B Benchmark (With vs Without DevForge) — **BLOCKED / NOT EXECUTED**
- Attempted live baseline `claude -p` run in `%TEMP%\devforge-acceptance\baseline-a`.
- **Actual error returned**: `API Error: Connection refused — a firewall or proxy may be blocking it (ECONNREFUSED)`
- **Root cause found**: `ANTHROPIC_BASE_URL` in the environment is set to `http://localhost:20128`, which is not currently listening.
- Because the local API proxy was unreachable (and was left untouched), **no live A/B before-and-after LLM metrics were fabricated**. Once `localhost:20128` is started (or `ANTHROPIC_BASE_URL` is changed), run `claude -p` against `%TEMP%\devforge-acceptance\base` to collect live A/B timings.

### Additional Real Limitations Found
1. **Windows PowerShell 5.1 quote stripping**: `claude mcp add-json` dropped inner JSON double quotes when invoked from PS 5.1. Fixed in `scripts/install.ps1` v1.1.0 by safely backing up and merging `~/.claude.json` directly.
2. **Session restart required for new MCP servers**: Antigravity's built-in `browser` subagent did not see newly registered `chrome-devtools` in this already-running session. Restart Antigravity / open a new session to load all 11 newly registered MCP tools.
3. **Serena cold-start download**: First `uvx` pull exceeded `90s` on ~35 KB/s throughput. Run `uvx --from git+https://github.com/oraios/serena serena --help` once on a faster connection to warm the cache.
4. **Pending User Authentication (6 remote MCPs)**: Figma, 21st.dev, GitHub, Supabase, Vercel, and Sentry require your interactive OAuth / API-key sign-in. No credentials were fabricated.

---

## 7. Backups & Rollback Instructions

### Pre-Install Backups Created
- `%USERPROFILE%\.devforge\backups\pre-v1.1.0_20261219_200120\` (all 5 original configs prior to any change)
- `%USERPROFILE%\.devforge\backups\20261219_200730\` (Antigravity `mcp_config.json` backup)
- `%USERPROFILE%\.devforge\backups\20261219_201056\` (Claude Code `CLAUDE.md` & `settings.json` backups)

### Rollback / Uninstall
```powershell
# Safe DevForge-only uninstall (preserves StitchMCP, existing skills, and backups)
.\devforge\scripts\uninstall.ps1 -DryRun
.\devforge\scripts\uninstall.ps1

# Re-enable SwiftCode in Antigravity if desired:
# Set plugins.swiftcode.enabled = true in %USERPROFILE%\.gemini\config\config.json
```
