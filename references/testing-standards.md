# Testing & Browser Verification Standards

Match verification depth to the active execution mode — never run heavy suites unnecessarily for trivial edits, and never skip checks for risky changes.

## Verification Pyramid by Mode

| Mode | Minimum Verification |
| :--- | :--- |
| **FAST** | Narrowest relevant check: syntax/typecheck/lint + focused unit test (or single browser check if UI tweak). |
| **BUILD** | Typecheck + lint + affected unit/integration tests + Playwright/DevTools visual verification for UI changes. |
| **PRODUCTION** | Affected + security/auth regression tests + migration dry-run/rollback check + build verification + browser smoke test + release checklist. |

## Browser Verification Checklist (Playwright MCP / Chrome DevTools MCP)

When verifying a running web app:

1. Start/confirm the app responds cleanly (never probe blindly without checking target URL).
2. Capture **console errors** and **uncaught page errors**.
3. Capture **failed network requests** (HTTP `>= 400`, CORS, blocked assets).
4. Inspect **accessibility snapshot** (roles, labels, heading order, keyboard focus).
5. Capture **screenshots** at relevant viewports: `390px`, `768px`, `1024px`, `1440px`, `1920px`.
6. Check horizontal overflow (`document.documentElement.scrollWidth <= window.innerWidth`).
7. Exercise critical interactions: forms (valid & invalid), buttons, modals/dialogs (`Escape`), mobile nav, tab order.
8. For performance-sensitive views, inspect LCP/CLS/INP and render-blocking assets via Chrome DevTools MCP.

## Playwright vs Chrome DevTools Selection

- **Playwright MCP**: E2E user flows, cross-viewport checks, structured accessibility snapshots, multi-page navigation, writing repeatable test specs.
- **Chrome DevTools MCP**: Live console/network debugging, computed CSS inspection, performance traces, memory/Core Web Vitals profiling.
- Use **only one** unless the task genuinely needs both.

## Honest Reporting

- Distinguish **passed**, **failed**, and **unexecuted** checks.
- If a browser runtime, DB, or credential is missing in the environment, report the exact limitation instead of implying visual or E2E correctness from source code alone.
