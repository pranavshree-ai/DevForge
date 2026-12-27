# Verification & Security Report

Generated from actual command executions on **2026-12-19**.

## Summary

| Check Suite | Status | Evidence |
| :--- | :--- | :--- |
| Structure, registry, routing & security hygiene (`tests/routing/test_router.py`) | **PASSED** (18/18) | 1 `SKILL.md`, 15 unique integrations, all JSON valid, 0 secret pattern matches, word-boundary routing verified, Antigravity & Claude Code safety hooks verified |
| Sandboxed install/update/uninstall (`tests/installation/test_install_lifecycle.ps1`) | **PASSED** (all assertions) | Tested DryRun, backup creation, merging while preserving pre-existing `StitchMCP`, `existing-skill`, `CLAUDE.md`, `settings.model`, `user-custom` MCP, idempotent update (1 marker, 1 hook), and clean uninstall |
| Deterministic routing benchmark (`tests/benchmarks/run_benchmark.py`) | **PASSED** | `10/10` mode matches, avg `2.0/15` primary tools selected, `10.344 ms` total routing time |
| Live HTTP MCP reachability (`scripts/doctor.ps1 -Network`) | **PASSED** | Verified live responses for Figma (405), Context7 (405), GitHub (401), Supabase (401), Vercel (401), Sentry (401) |
| Real npm package & license verification (`npm view`) | **PASSED** | Pinned live versions for all 7 npm packages; corrected `chrome-devtools-mcp` license to `BSD-3-Clause` |
| Installable ZIP package (`devforge-1.0.0.zip`) | **PASSED** | Verified archive created and non-empty |
| Live stdio MCP `initialize` handshake (`doctor.ps1 -ProbeStdio`) | **UNEXECUTED** | Avoided downloading large Chromium/Playwright & npm caches unprompted; ready to run locally with `-ProbeStdio` |
| Live global installation into `~/.gemini/config/` & `~/.claude/` | **UNEXECUTED** | Left for user authorization so existing SwiftCode & `StitchMCP` configs are not altered unprompted |
| macOS/Linux bash scripts (`install.sh`, `doctor.sh`) | **UNEXECUTED** | Current environment is Windows PowerShell 5.1 |
| Live A/B LLM benchmark runs (with vs without DevForge) | **UNEXECUTED** | Reproducible 10-task harness provided in `tests/benchmarks/`; no fabricated metrics |

## Issues Found & Fixed During Verification

1. **Keyword substring collision in `scripts/router.py`**: `"token"` matched `"tokens"` in `"Figma tokens"`, `"inp"` matched `"input"`, and incidental UI words (`"component"`, `"dashboard"`) escalated bug-fix/E2E tasks to `BUILD`. Fixed with word-boundary regexes, `"design token(s)"` disambiguation, and bug-fix/testing precedence (`10/10` benchmark matches, `18/18` unit tests passing).
2. **PowerShell 5.1 single-element array unrolling in `scripts/install.ps1` / `uninstall.ps1`**: Returning an array from `ConvertTo-HashtableDeep` unrolled 1-item `PreToolUse` arrays, breaking idempotency on second run. Fixed with `System.Collections.ArrayList` + `return ,$arr`. Full sandboxed lifecycle now passes cleanly.

## Security Verification

- **0 hardcoded API keys/tokens/private keys** detected across all text files in `devforge/`.
- **Least-privilege defaults**: `github-mcp` defaults to `/readonly`, `supabase-mcp` defaults to `read_only=true&features=docs,database,debugging`, production deploys/destructive DB ops/force-push require explicit confirmation.
- **No unverified remote script execution** (`curl | sh`, `irm | iex` flagged by `safety_guard.py`).
- **Prompt-injection defense** enforced in `SKILL.md` and `references/security-standards.md`.
- **Fail-open safety hook** verified with malformed JSON input.
