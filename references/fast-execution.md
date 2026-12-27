# DevForge Fast Execution Engine (Native Capability #15)

The Fast Execution Engine minimizes **time to first meaningful edit (TTFE)** and total tool overhead while preserving correctness and security. (Note: TTFE is measured, never guaranteed to a fixed millisecond ceiling.)

## Execution Loop

1. **Parse Goal**: Identify exact deliverable and acceptance check in one pass.
2. **Locate Minimally**: Search for the specific symbol, route, component, or error string (1–2 targeted queries). Use Serena MCP only when AST/LSP cross-file semantics materially beat ripgrep.
3. **Read Targeted Windows**: Read only relevant files and immediate callers/tests. Batch independent reads in parallel.
4. **Edit Immediately**: Apply the smallest coherent patch using native edit tools. Do not rewrite unrelated working code.
5. **Verify Proportionally**: Run the narrowest meaningful check (syntax, typecheck, lint, single unit test, or focused Playwright check). Do not run the full test suite for trivial changes.
6. **Fix & Report**: Fix regressions introduced by your edits. Report changed files, checks run, and unexecuted limits.

## Anti-Patterns to Eliminate

- Full repository audits before simple edits
- Unnecessary architecture memos or plan documents for FAST/small BUILD tasks
- Re-reading unchanged files already in context
- Speculative refactors outside task scope
- Repeated status narration between routine tool calls
- Asking the user questions when a safe, reversible default exists
- Guessing library APIs when Context7 MCP or local type definitions can verify them

## Local Non-Secret Context Cache

For repeated sessions in the same project, DevForge supports an optional local cache at `.devforge/cache.json` (add `.devforge/` to `.gitignore`).

**Allowed fields**:
- Detected stack/framework & package manager
- Test, lint, typecheck, and build commands
- Design system token file path (`globals.css`, `tailwind.config.*`, `components.json`)
- File `mtime`/size + Git `HEAD` SHA for instant invalidation

**Strictly forbidden**:
- Secrets, `.env` contents, tokens, credentials, user PII
- Stale cache overriding current source code (always verify `HEAD` + `mtime` before trusting)

## TTFE Measurement

In benchmarks and diagnostics, measure:
- `t_start`: task prompt received
- `t_first_edit`: timestamp of first meaningful source-file modification
- `ttfe_ms = (t_first_edit - t_start) * 1000`
- Total wall time, tool call count, and verification pass/fail.
