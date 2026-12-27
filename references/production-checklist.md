# Production Release & Readiness Checklist

Apply in **PRODUCTION** mode or when asked to prepare/verify a commercial release. Do **not** claim production-readiness while required items remain unverified.

## 1. Functional & Build Readiness
- Clean production build succeeds with zero errors (`npm run build` / equivalent).
- Type checking and linting pass on changed modules.
- Unit, integration, and critical E2E smoke tests pass.
- No leftover debug statements, mock stubs in live paths, or dead temp files.

## 2. Security & Compliance
- Auth, session handling, RBAC, and tenant isolation verified server-side.
- No hardcoded secrets in source, git diff, or client bundle (`NEXT_PUBLIC_*` / `VITE_*` audited).
- Input validation, CSRF/XSS/SSRF/SQLi checks reviewed for changed endpoints.
- Dependency vulnerability check reviewed (`npm audit` / `pip-audit` where available).
- Security headers (CSP, HSTS, X-Content-Type-Options, Referrer-Policy) configured appropriately.

## 3. Database & State Safety
- Migrations tested forward and rollback strategy documented.
- Backup/recovery procedure confirmed before destructive schema work.
- RLS policies (if Postgres/Supabase) tested for cross-tenant leakage.
- Connection pooling, timeouts, and indexes verified for hot paths.

## 4. Observability & Incident Readiness
- Structured logging and error tracking (e.g., Sentry) wired without leaking PII.
- Health/readiness endpoint responds accurately.
- Alerts/monitoring cover error rate, latency, and critical background jobs.
- Rollback procedure tested or explicitly documented.

## 5. Performance, Accessibility & SEO
- Critical routes checked at desktop & mobile viewports with zero console/network errors.
- Core Web Vitals/bundle regressions checked for frontend releases.
- Public metadata, sitemap, robots, and canonical tags verified where applicable.

## 6. Deployment Authorization Gate
- Present exact target environment, changed env vars, pending migrations, and rollback plan.
- Obtain **explicit user approval** before triggering a production deploy or modifying live infrastructure.
