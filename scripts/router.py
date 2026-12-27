#!/usr/bin/env python3
"""DevForge Intelligent Task Classifier & Minimal Tool Router.

Zero external dependencies (Python 3.9+ stdlib).
Classifies a task into the 14 DevForge categories, chooses FAST / BUILD / PRODUCTION
mode, and selects the smallest sufficient combination of integrations.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REGISTRY_PATH = Path(__file__).resolve().parent.parent / "references" / "tool-registry.json"

CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "security-issue": (
        "auth", "authentication", "authorization", "oauth", "jwt", "session", "password",
        "secret", "api key", "token", "csrf", "xss", "sqli", "sql injection", "ssrf",
        "idor", "owasp", "vulnerability", "cve", "rbac", "rls", "multi-tenant", "tenant",
        "payment", "stripe", "billing", "webhook signature", "encryption", "security",
    ),
    "database-operation": (
        "database", "migration", "migrate", "schema", "postgres", "postgresql", "supabase",
        "sql", "query", "index", "mongodb", "redis", "prisma", "drizzle", "drop table",
        "truncate", "seed", "rollback", "rls",
    ),
    "deployment": (
        "deploy", "deployment", "release", "production", "prod", "ci/cd", "pipeline",
        "vercel", "docker", "kubernetes", "domain", "dns", "env var", "environment variable",
    ),
    "production-incident": (
        "incident", "outage", "down", "500", "502", "503", "504", "sentry", "stack trace",
        "crash", "memory leak", "prod error", "production error", "regression in prod",
    ),
    "ui-redesign": (
        "redesign", "rebrand", "visual overhaul", "modernize ui", "design system",
        "figma", "palette", "typography", "theme", "aesthetic", "make it look",
    ),
    "new-frontend-feature": (
        "new page", "landing page", "dashboard", "modal", "dialog", "form", "table",
        "navbar", "sidebar", "card", "component", "chart", "ui", "frontend", "react",
        "next.js", "nextjs", "vue", "svelte", "angular", "shadcn", "tailwind",
    ),
    "new-backend-feature": (
        "api endpoint", "endpoint", "route handler", "rest api", "graphql", "backend",
        "fastapi", "flask", "django", "express", "node.js", "server action", "webhook",
        "background job", "queue", "cron", "rate limit",
    ),
    "full-stack-feature": (
        "full-stack", "fullstack", "end-to-end feature", "crud app", "dashboard with api",
        "signup flow", "checkout flow", "settings page with backend",
    ),
    "architecture-change": (
        "architecture", "architect", "monorepo", "microservice", "refactor across",
        "modularize", "extract service", "system design", "state management migration",
        "multi-tenant",
    ),
    "performance-optimization": (
        "performance", "slow", "optimize", "latency", "bundle size", "lighthouse",
        "core web vitals", "lcp", "cls", "inp", "caching", "cache", "waterfall", "n+1",
        "re-render", "profile", "trace",
    ),
    "testing": (
        "test", "e2e", "end-to-end", "playwright", "unit test", "integration test",
        "spec", "coverage", "assertion", "vitest", "jest", "pytest", "smoke test",
    ),
    "seo": (
        "seo", "meta tag", "open graph", "sitemap", "robots.txt", "canonical",
        "structured data", "json-ld", "search ranking", "accessibility audit", "metadata",
    ),
    "bug-fix": (
        "fix", "bug", "error", "broken", "doesn't work", "not working", "failing",
        "console error", "typeerror", "null pointer", "undefined", "crash", "exception",
        "404", "issue",
    ),
    "small-code-change": (
        "button", "color", "spacing", "padding", "margin", "rename", "typo", "copy",
        "label", "tweak", "small", "minor", "style", "css", "border", "font size",
    ),
}

PRODUCTION_CATEGORIES = {
    "security-issue",
    "database-operation",
    "deployment",
    "production-incident",
}

BUILD_CATEGORIES = {
    "ui-redesign",
    "new-frontend-feature",
    "new-backend-feature",
    "full-stack-feature",
    "architecture-change",
    "performance-optimization",
}

CATEGORY_REFERENCES: dict[str, list[str]] = {
    "small-code-change": ["references/fast-execution.md"],
    "bug-fix": ["references/fast-execution.md"],
    "ui-redesign": ["references/design-intelligence.md", "references/frontend-standards.md"],
    "new-frontend-feature": ["references/design-intelligence.md", "references/frontend-standards.md"],
    "new-backend-feature": ["references/backend-standards.md"],
    "full-stack-feature": [
        "references/design-intelligence.md",
        "references/frontend-standards.md",
        "references/backend-standards.md",
        "references/testing-standards.md",
    ],
    "database-operation": ["references/backend-standards.md", "references/security-standards.md"],
    "architecture-change": ["references/backend-standards.md", "references/fast-execution.md"],
    "performance-optimization": ["references/frontend-standards.md", "references/fast-execution.md"],
    "security-issue": ["references/security-standards.md", "references/production-checklist.md"],
    "testing": ["references/testing-standards.md"],
    "seo": ["references/frontend-standards.md"],
    "deployment": ["references/production-checklist.md", "references/security-standards.md"],
    "production-incident": ["references/production-checklist.md", "references/testing-standards.md"],
}


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _has_keyword(text: str, kw: str) -> bool:
    if " " in kw or "/" in kw or "-" in kw:
        return kw in text
    return re.search(rf"\b{re.escape(kw)}\b", text) is not None


def classify_task(prompt: str) -> list[str]:
    text = prompt.lower()
    # Disambiguate "design token(s)" / "figma token(s)" from auth tokens
    sec_text = re.sub(r"\b(design|figma|color|css|theme|spacing)\s+tokens?\b", "design-vars", text)
    scores: dict[str, int] = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        hay = sec_text if category == "security-issue" else text
        score = sum(1 for kw in keywords if _has_keyword(hay, kw))
        if score > 0:
            scores[category] = score

    if not scores:
        return ["small-code-change"]

    # When a task is explicitly a bug fix or test addition, don't let incidental UI nouns
    # (like "component" or "dashboard") hijack the primary category into BUILD mode.
    if _has_keyword(text, "fix") or _has_keyword(text, "bug") or _has_keyword(text, "failing"):
        scores["bug-fix"] = scores.get("bug-fix", 0) + 2
        if not any(w in text for w in ("new page", "redesign", "build a", "create a")):
            scores.pop("new-frontend-feature", None)
    if _has_keyword(text, "playwright") or _has_keyword(text, "e2e") or "end-to-end test" in text:
        scores["testing"] = scores.get("testing", 0) + 2
        if not any(w in text for w in ("build a", "redesign", "implement a new page")):
            scores.pop("new-frontend-feature", None)

    # Sort by descending specificity/score, keeping deterministic tie-break
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [cat for cat, _ in ordered]


def select_mode(categories: list[str], prompt: str, override: str | None = None) -> str:
    text = re.sub(r"\b(design|figma|color|css|theme|spacing)\s+tokens?\b", "design-vars", prompt.lower())
    risk_hits = any(
        _has_keyword(text, kw)
        for kw in (
            "auth", "authentication", "payment", "stripe", "billing", "migration",
            "drop table", "secret", "credential", "multi-tenant", "production deploy",
            "prod deploy", "security", "rls", "rbac", "sql", "database",
        )
    )
    computed = "FAST"
    if any(c in PRODUCTION_CATEGORIES for c in categories) or risk_hits:
        computed = "PRODUCTION"
    elif any(c in BUILD_CATEGORIES for c in categories):
        computed = "BUILD"

    # Respect user override except never downgrade mandatory safety gates from PRODUCTION
    if override:
        ov = override.upper()
        if ov in ("FAST", "BUILD", "PRODUCTION"):
            if computed == "PRODUCTION" and risk_hits and ov == "FAST":
                return "PRODUCTION"
            return ov
    return computed


def select_tools(
    prompt: str,
    categories: list[str],
    mode: str,
    registry: dict[str, Any],
    context: dict[str, Any] | None = None,
) -> tuple[list[str], list[str], list[str]]:
    """Return (primary_tool_ids, optional_tool_ids, reference_files)."""
    text = prompt.lower()
    ctx = context or {}
    primary: list[str] = ["devforge-fast-engine"]
    optional: list[str] = []
    refs: list[str] = []

    def add_primary(tool_id: str) -> None:
        if tool_id not in primary:
            primary.append(tool_id)

    def add_optional(tool_id: str) -> None:
        if tool_id not in primary and tool_id not in optional:
            optional.append(tool_id)

    for cat in categories:
        for ref in CATEGORY_REFERENCES.get(cat, []):
            if ref not in refs:
                refs.append(ref)

    cat_set = set(categories)

    # Small isolated edits should stay ultra-lean
    if categories == ["small-code-change"] and mode == "FAST":
        return primary, [], refs or ["references/fast-execution.md"]

    # Design intelligence
    if cat_set & {"ui-redesign", "new-frontend-feature", "full-stack-feature"}:
        add_primary("ui-ux-pro-max")
        add_primary("anthropic-frontend-design")
        if "figma" in text or ctx.get("has_figma_url"):
            add_primary("figma-mcp")
        if "shadcn" in text or ctx.get("has_components_json"):
            add_primary("shadcn-mcp")
        elif "ui-redesign" in cat_set:
            add_optional("shadcn-mcp")
        if "21st" in text or "magic mcp" in text:
            add_optional("magic-21st-mcp")

    # Docs lookup
    if (
        cat_set & {"new-backend-feature", "full-stack-feature", "architecture-change"}
        or any(k in text for k in ("docs", "api", "version", "sdk", "library", "next.js", "fastapi", "prisma"))
    ):
        add_optional("context7-mcp")

    # Semantic search for larger refactors/architecture
    if "architecture-change" in cat_set or "refactor" in text:
        add_optional("serena-mcp")

    # Performance & Vercel React best practices
    if cat_set & {"performance-optimization", "seo"} or any(
        k in text for k in ("next.js", "nextjs", "react", "lighthouse", "vitals")
    ):
        add_primary("vercel-agent-skills")

    # Browser & visual verification
    if "testing" in cat_set or "e2e" in text or "playwright" in text:
        add_primary("playwright-mcp")
    elif mode in ("BUILD", "PRODUCTION") and (
        cat_set & {"ui-redesign", "new-frontend-feature", "full-stack-feature"}
    ):
        add_primary("playwright-mcp")

    if any(_has_keyword(text, k) for k in ("console error", "network", "devtools", "trace", "lcp", "cls", "inp", "seo", "performance")):
        add_primary("chrome-devtools-mcp")

    # Infrastructure & incidents
    if "supabase" in text or ("database-operation" in cat_set and ctx.get("uses_supabase", False)):
        add_primary("supabase-mcp")
    elif "database-operation" in cat_set:
        add_optional("supabase-mcp")

    if "vercel" in text or "deployment" in cat_set:
        add_optional("vercel-mcp")

    if "sentry" in text or "production-incident" in cat_set:
        add_primary("sentry-mcp")

    if any(k in text for k in ("github", "pull request", "pr ", "issue", "actions", "ci")):
        add_optional("github-mcp")

    # Ensure every returned ID exists in registry
    valid_ids = {item["id"] for item in registry.get("integrations", [])}
    primary = [t for t in primary if t in valid_ids]
    optional = [t for t in optional if t in valid_ids]

    return primary, optional, refs or ["references/fast-execution.md"]


def resolve_fallbacks(
    tool_ids: list[str],
    registry: dict[str, Any],
    authenticated_ids: set[str] | None = None,
    unavailable_ids: set[str] | None = None,
) -> tuple[list[str], list[dict[str, str]]]:
    """Return (active_tools, fallback_actions) without blocking on unauthenticated optional tools."""
    auth_ok = authenticated_ids or set()
    unavail = unavailable_ids or set()
    by_id = {item["id"]: item for item in registry.get("integrations", [])}
    active: list[str] = []
    fallbacks: list[dict[str, str]] = []

    for tid in tool_ids:
        item = by_id.get(tid)
        if not item:
            continue
        tier = item.get("capabilityTier", "local-operational")
        needs_auth = tier == "optional-auth" or bool(item.get("authRequired"))
        if tid in unavail or (needs_auth and tid not in auth_ok):
            reason = "unavailable" if tid in unavail else "optional-auth-missing"
            fallbacks.append({
                "tool": tid,
                "reason": reason,
                "capabilityTier": "unavailable-fallback" if tid in unavail else tier,
                "fallback": item.get("fallbackStrategy", "Native agent capability"),
                "blocking": "false",
            })
        else:
            active.append(tid)
    if "devforge-fast-engine" not in active and "devforge-fast-engine" in by_id:
        active.insert(0, "devforge-fast-engine")
    return active, fallbacks


def route_task(
    prompt: str,
    mode_override: str | None = None,
    context: dict[str, Any] | None = None,
    registry: dict[str, Any] | None = None,
    authenticated_ids: set[str] | None = None,
    unavailable_ids: set[str] | None = None,
) -> dict[str, Any]:
    reg = registry or load_registry()
    categories = classify_task(prompt)
    mode = select_mode(categories, prompt, mode_override)
    primary, optional, refs = select_tools(prompt, categories, mode, reg, context)
    active_primary, fallbacks_used = resolve_fallbacks(
        primary, reg, authenticated_ids=authenticated_ids, unavailable_ids=unavailable_ids
    )
    approval_required = mode == "PRODUCTION" and any(
        kw in prompt.lower()
        for kw in (
            "deploy", "drop table", "truncate", "delete prod", "force push",
            "git push --force", "billing", "rotate secret", "migration",
        )
    )
    return {
        "prompt": prompt,
        "mode": mode,
        "categories": categories,
        "primaryTools": primary,
        "activeTools": active_primary,
        "fallbacks": fallbacks_used,
        "authBlocked": False,
        "optionalTools": optional,
        "referencesToLoad": refs,
        "approvalGateRequired": approval_required,
        "totalRegistryIntegrations": len(reg.get("integrations", [])),
        "selectedCount": len(primary),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="DevForge Intelligent Tool Router")
    parser.add_argument("prompt", nargs="?", help="Task prompt to classify and route")
    parser.add_argument("--mode", choices=["FAST", "BUILD", "PRODUCTION"], help="Optional mode override")
    parser.add_argument("--has-figma", action="store_true", help="Workspace/prompt includes a Figma URL")
    parser.add_argument("--has-components-json", action="store_true", help="Project contains components.json")
    parser.add_argument("--uses-supabase", action="store_true", help="Project uses Supabase")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    prompt = args.prompt
    if not prompt:
        prompt = sys.stdin.read().strip()
    if not prompt:
        parser.error("Provide a task prompt as an argument or on stdin.")

    result = route_task(
        prompt,
        mode_override=args.mode,
        context={
            "has_figma_url": args.has_figma,
            "has_components_json": args.has_components_json,
            "uses_supabase": args.uses_supabase,
        },
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Mode: {result['mode']}")
        print(f"Categories: {', '.join(result['categories'])}")
        print(f"Primary Tools ({result['selectedCount']}/{result['totalRegistryIntegrations']}): {', '.join(result['primaryTools'])}")
        if result["fallbacks"]:
            fb_str = "; ".join(f"{f['tool']} -> {f['fallback']}" for f in result["fallbacks"])
            print(f"Automatic Fallbacks (non-blocking): {fb_str}")
        if result["optionalTools"]:
            print(f"Optional Tools: {', '.join(result['optionalTools'])}")
        print(f"References to Load: {', '.join(result['referencesToLoad'])}")
        print(f"Approval Gate Required: {result['approvalGateRequired']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
