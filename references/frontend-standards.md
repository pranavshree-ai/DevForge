# Frontend, Performance, SEO & Visual Standards

Incorporates distilled performance guidance from **Vercel Agent Skills** (MIT) alongside cross-framework best practices (React, Next.js, Vue, Angular, Svelte).

## 1. Framework & Rendering Performance

- **Eliminate waterfalls**: Parallelize independent server/client fetches (`Promise.all` / server streaming).
- **Bundle discipline**: Prefer direct imports, dynamic-import heavy charts/editors, avoid shipping server-only libraries to client bundles.
- **Re-render control**: Keep state close to consumers; avoid unnecessary effect chains and derived state duplicated in `useState`.
- **Server/Client boundary** (Next.js/React): Default to Server Components where supported; push `'use client'` to leaf interactive widgets.
- **Media & Fonts**: Explicit `width`/`height` or `aspect-ratio` to prevent CLS; lazy-load below-the-fold images; `font-display: swap` or framework font loader.
- **Caching**: Use framework/CDN cache headers intentionally; never cache user-specific or authenticated responses publicly.

## 2. Accessibility (WCAG 2.1 AA Baseline)

- Semantic HTML (`header`, `nav`, `main`, `section`, `button`, `a`) — no `<div onClick>`.
- Visible `:focus-visible` outlines on every interactive control.
- Skip link for complex navigation; proper heading order (`h1` once per view).
- Color never sole indicator of state (pair with icon/label).
- Respect `@media (prefers-reduced-motion: reduce)`.
- Traps/restores focus cleanly inside modals, drawers, and dialogs (`Escape` closes).

## 3. SEO Essentials (Public Pages)

- Unique `<title>` and `<meta name="description">`, canonical URL.
- Open Graph & Twitter Card metadata for shareable pages.
- Clean heading hierarchy, descriptive `alt` text, crawlable `<a>` links.
- `robots.txt`, `sitemap.xml`, and structured data (JSON-LD) where relevant.
- Avoid blocking LCP with large unoptimized hero assets or client-only blank shells.

## 4. Visual Verification Loop

For meaningful frontend changes, run when Playwright MCP or Chrome DevTools MCP (or host browser tool) is available:

`Build → Launch → Inspect → Screenshot → Evaluate → Fix → Re-verify`

Viewports to verify when layout-relevant:
- `390px` (mobile)
- `768px` (tablet)
- `1024px` (laptop)
- `1440px` (desktop)
- `1920px` (large desktop)

Check: horizontal overflow, text clipping, alignment, spacing, wrapping, mobile nav, forms/buttons/dialogs, keyboard focus, console errors, failed network requests (`>=400`), CLS/layout shifts, contrast, and load performance.

If browser verification is unavailable in the current environment, **explicitly report that visual verification was not executed**.
