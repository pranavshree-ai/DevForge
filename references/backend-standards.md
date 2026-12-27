# Backend, API & Database Engineering Standards

Stack-aware engineering defaults for Node.js, Express, Next.js API/Server Actions, Python (FastAPI, Flask, Django), PostgreSQL/Supabase, MongoDB, Redis, Docker, and similar stacks. **Adapt to the repository's existing stack; never force a rewrite.**

## Architecture & Modularity

- Separate transport/HTTP handlers, business logic/services, and persistence/repository layers when a module grows beyond trivial size.
- Validate all external input at system boundaries (Zod, Pydantic, Marshmallow, schema validators). Return structured, consistent error payloads with proper HTTP status codes — never leak stack traces or internal SQL to clients.
- Use explicit typing (TypeScript strict types, Python type hints) where supported.

## Database & Transaction Safety

- Parameterized queries / ORM bindings **always** — never concatenate untrusted input into SQL/NoSQL queries.
- Wrap multi-step state mutations in atomic transactions.
- Design migrations to be reversible and backward-compatible (expand-and-contract for zero-downtime column renames/drops).
- Index foreign keys and hot filter/sort columns; watch for N+1 queries and unbounded `SELECT *` without pagination.
- For Supabase/PostgreSQL multi-tenant apps: enforce **Row Level Security (RLS)** on every tenant-owned table and verify policies against cross-tenant reads/writes.
- **Safety gate**: Default Supabase MCP to read-only. Require explicit user confirmation for destructive schema changes, data deletes, or production migrations.

## Reliability & Operations

- Idempotency keys for webhook handlers, payments, and retryable mutations.
- Explicit timeouts on outbound HTTP/DB calls; bounded retries with jitter only for safe/idempotent operations.
- Rate limiting on auth, public write, and expensive AI/search endpoints.
- Structured JSON logging with request/correlation IDs (never log passwords, tokens, cookies, or PII).
- Health endpoints (`/health`, `/ready`) distinguishing liveness from dependency readiness.
- Background jobs for slow work (email, exports, heavy media) rather than blocking request threads.
- Keep environment configuration validated at startup via schema; fail fast on missing required config.
- Never silently ship mock implementations in production-critical paths unless explicitly requested.
