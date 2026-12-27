#!/usr/bin/env python3
"""DevForge Automated Routing, Registry & Security Hygiene Tests."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import router  # noqa: E402

SECRET_PATTERNS = [
    re.compile(r"sk-[a-zA-Z0-9]{20,}"),
    re.compile(r"ghp_[a-zA-Z0-9]{20,}"),
    re.compile(r"github_pat_[a-zA-Z0-9_]{20,}"),
    re.compile(r"sbp_[a-zA-Z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


class TestToolRegistryAndStructure(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = router.load_registry()

    def test_exactly_one_primary_skill_md(self) -> None:
        skills = list(ROOT_DIR.rglob("SKILL.md"))
        self.assertEqual(len(skills), 1, f"Expected exactly 1 SKILL.md, found: {skills}")
        self.assertEqual(skills[0], ROOT_DIR / "SKILL.md")

    def test_skill_frontmatter_and_conciseness(self) -> None:
        text = (ROOT_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: devforge", text)
        self.assertIn("description:", text)
        self.assertLess(len(text.splitlines()), 120, "Primary SKILL.md must remain concise")

    def test_registry_has_15_unique_integrations(self) -> None:
        items = self.registry["integrations"]
        self.assertEqual(len(items), 15)
        ids = [i["id"] for i in items]
        self.assertEqual(len(ids), len(set(ids)))
        numbers = sorted(i["number"] for i in items)
        self.assertEqual(numbers, list(range(1, 16)))

    def test_registry_required_fields(self) -> None:
        required = {
            "id", "name", "type", "officialSource", "supportedAgents",
            "supportedTransports", "authRequired", "requiredEnvVars",
            "installMethod", "capabilities", "taskCategories",
            "permissions", "estimatedOverhead", "healthCheckMethod",
            "fallbackStrategy", "availability", "license",
        }
        for item in self.registry["integrations"]:
            missing = required - set(item.keys())
            self.assertFalse(missing, f"{item['id']} missing fields: {missing}")

    def test_no_hardcoded_secrets_in_package(self) -> None:
        text_exts = {".md", ".json", ".py", ".ps1", ".sh", ".txt", ""}
        for path in ROOT_DIR.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            if path.suffix.lower() not in text_exts:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pat in SECRET_PATTERNS:
                self.assertIsNone(pat.search(content), f"Potential secret match in {path}: {pat.pattern}")

    def test_json_configs_parse_cleanly(self) -> None:
        for jp in ROOT_DIR.rglob("*.json"):
            with jp.open("r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIsInstance(data, dict, f"Invalid top-level JSON object in {jp}")


class TestIntelligentRouter(unittest.TestCase):
    def test_small_button_change_stays_fast_and_minimal(self) -> None:
        res = router.route_task("Change a button color from blue to slate")
        self.assertEqual(res["mode"], "FAST")
        self.assertEqual(res["primaryTools"], ["devforge-fast-engine"])
        self.assertEqual(res["selectedCount"], 1)
        self.assertFalse(res["approvalGateRequired"])

    def test_dashboard_redesign_triggers_build_and_design_browser(self) -> None:
        res = router.route_task("Redesign the analytics dashboard with Figma tokens", context={"has_figma_url": True, "has_components_json": True})
        self.assertEqual(res["mode"], "BUILD")
        self.assertIn("ui-ux-pro-max", res["primaryTools"])
        self.assertIn("anthropic-frontend-design", res["primaryTools"])
        self.assertIn("figma-mcp", res["primaryTools"])
        self.assertIn("shadcn-mcp", res["primaryTools"])
        self.assertIn("playwright-mcp", res["primaryTools"])

    def test_auth_change_escalates_to_production_and_blocks_fast_override(self) -> None:
        res = router.route_task("Implement authentication with JWT and RBAC", mode_override="FAST")
        self.assertEqual(res["mode"], "PRODUCTION")
        self.assertIn("references/security-standards.md", res["referencesToLoad"])

    def test_destructive_migration_requires_approval(self) -> None:
        res = router.route_task("Run a Supabase database migration to drop table old_logs")
        self.assertEqual(res["mode"], "PRODUCTION")
        self.assertTrue(res["approvalGateRequired"])
        self.assertIn("supabase-mcp", res["primaryTools"])

    def test_console_error_selects_chrome_devtools(self) -> None:
        res = router.route_task("Resolve a browser console error on checkout")
        self.assertIn("chrome-devtools-mcp", res["primaryTools"])

    def test_production_incident_selects_sentry(self) -> None:
        res = router.route_task("Investigate a 500 production incident stack trace from Sentry")
        self.assertEqual(res["mode"], "PRODUCTION")
        self.assertIn("sentry-mcp", res["primaryTools"])

    def test_e2e_test_selects_playwright(self) -> None:
        res = router.route_task("Add an end-to-end Playwright test for signup")
        self.assertIn("playwright-mcp", res["primaryTools"])
        self.assertIn("references/testing-standards.md", res["referencesToLoad"])

    def test_zero_config_fallbacks_never_block(self) -> None:
        cases = [
            ("Redesign checkout using Figma frame", {"has_figma_url": True}, "figma-mcp", "Stitch"),
            ("Fix Supabase SQL database query", {"uses_supabase": True}, "supabase-mcp", "SQLite"),
            ("Investigate Sentry production incident", {}, "sentry-mcp", "Structured logging"),
        ]
        for prompt, ctx, tool_id, fb_word in cases:
            res = router.route_task(prompt, context=ctx, authenticated_ids=set())
            self.assertFalse(res["authBlocked"])
            self.assertNotIn(tool_id, res["activeTools"])
            matched = [f for f in res["fallbacks"] if f["tool"] == tool_id]
            self.assertTrue(matched, f"Expected fallback for {tool_id} in {res}")
            self.assertIn(fb_word.lower(), matched[0]["fallback"].lower())

    def test_serena_unavailable_falls_back_to_native(self) -> None:
        res = router.route_task("Refactor module architecture across files", unavailable_ids={"serena-mcp"})
        self.assertFalse(res["authBlocked"])
        self.assertIn("devforge-fast-engine", res["activeTools"])

    def test_registry_capability_tiers_valid(self) -> None:
        valid = {"local-operational", "public-operational", "optional-auth", "unavailable-fallback", "unsupported"}
        reg = router.load_registry()
        for item in reg["integrations"]:
            self.assertIn(item.get("capabilityTier"), valid, f"Bad tier for {item['id']}")
        by_id = {i["id"]: i for i in reg["integrations"]}
        self.assertFalse(by_id["vercel-mcp"]["required"])
        self.assertTrue(by_id["vercel-agent-skills"]["required"])


class TestSafetyGuardHook(unittest.TestCase):
    GUARD = ROOT_DIR / "scripts" / "safety_guard.py"

    def _run_guard(self, agent: str, payload: dict) -> dict:
        proc = subprocess.run(
            [sys.executable, str(self.GUARD), "--agent", agent],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(proc.stdout)

    def test_antigravity_asks_on_force_push(self) -> None:
        out = self._run_guard("antigravity", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git push --force origin main"}}})
        self.assertEqual(out["decision"], "ask")

    def test_antigravity_allows_safe_test_command(self) -> None:
        out = self._run_guard("antigravity", {"toolCall": {"name": "run_command", "args": {"CommandLine": "npm test"}}})
        self.assertEqual(out["decision"], "allow")

    def test_claude_code_asks_on_drop_table(self) -> None:
        out = self._run_guard("claude-code", {"tool_input": {"command": "psql -c 'DROP TABLE users;'"}})
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_claude_code_allows_safe_status(self) -> None:
        out = self._run_guard("claude-code", {"tool_input": {"command": "git status"}})
        self.assertEqual(out, {})

    def test_malformed_input_prompts_ask_never_silent_allow(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(self.GUARD), "--agent", "antigravity"],
            input="NOT JSON",
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(json.loads(proc.stdout)["decision"], "ask")

    def test_empty_and_missing_fields_prompt_ask(self) -> None:
        proc_empty = subprocess.run(
            [sys.executable, str(self.GUARD), "--agent", "claude-code"],
            input="",
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(json.loads(proc_empty.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")
        proc_missing = subprocess.run(
            [sys.executable, str(self.GUARD), "--agent", "antigravity"],
            input=json.dumps({"toolCall": {"name": "run_command", "args": {}}}),
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(json.loads(proc_missing.stdout)["decision"], "ask")

    def test_catastrophic_format_denied(self) -> None:
        out = self._run_guard("antigravity", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Format-Volume -DriveLetter C"}}})
        self.assertEqual(out["decision"], "deny")

    def test_claude_code_denies_root_wipe_and_asks_unfiltered_delete(self) -> None:
        out_deny = self._run_guard("claude-code", {"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}})
        self.assertEqual(out_deny["hookSpecificOutput"]["permissionDecision"], "deny")
        out_ask = self._run_guard("claude-code", {"tool_name": "Bash", "tool_input": {"command": "psql -c 'DELETE FROM users;'"}})
        self.assertEqual(out_ask["hookSpecificOutput"]["permissionDecision"], "ask")


if __name__ == "__main__":
    unittest.main(verbosity=2)
