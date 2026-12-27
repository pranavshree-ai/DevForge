#!/usr/bin/env python3
"""DevForge Integration Health Checker (Doctor Engine).

Evaluates all 15 DevForge integrations honestly, distinguishing:
Configured vs Available vs Authenticated vs Operational.
Never marks an integration Operational merely because a config entry exists.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
REGISTRY_PATH = ROOT_DIR / "references" / "tool-registry.json"


def read_configured_servers() -> dict[str, set[str]]:
    """Read configured MCP server names from Antigravity and Claude Code configs (no secrets printed)."""
    result: dict[str, set[str]] = {"antigravity": set(), "claude-code": set()}

    agy_mcp = Path.home() / ".gemini" / "config" / "mcp_config.json"
    if agy_mcp.exists():
        try:
            data = json.loads(agy_mcp.read_text(encoding="utf-8"))
            result["antigravity"].update(data.get("mcpServers", {}).keys())
        except Exception:
            pass

    claude_json = Path.home() / ".claude.json"
    if claude_json.exists():
        try:
            data = json.loads(claude_json.read_text(encoding="utf-8"))
            result["claude-code"].update(data.get("mcpServers", {}).keys())
        except Exception:
            pass

    return result


def check_http_endpoint(url: str, timeout: float = 5.0) -> tuple[str, str]:
    """Probe Streamable HTTP MCP endpoint reachability and auth requirement."""
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"Accept": "application/json, text/event-stream", "User-Agent": "DevForge-Doctor/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return "reachable", f"HTTP {resp.status}"
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            return "auth-required", f"HTTP {e.code} (endpoint live; OAuth/token required)"
        if e.code in (400, 404, 405, 406, 415):
            # Typical for GET against a POST-only Streamable HTTP MCP endpoint
            return "reachable", f"HTTP {e.code} (endpoint responds; expects POST JSON-RPC)"
        return "error", f"HTTP {e.code}"
    except Exception as exc:
        return "unreachable", str(exc)


def probe_stdio_mcp(command: str, args: list[str], timeout: float = 15.0) -> tuple[bool, str]:
    """Send a real MCP JSON-RPC initialize request over stdio and verify server response."""
    resolved = shutil.which(command)
    if not resolved:
        return False, f"Binary not found: {command}"

    init_msg = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "devforge-doctor", "version": "1.0.0"},
        },
    }) + "\n"

    try:
        proc = subprocess.Popen(
            [resolved, *args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            assert proc.stdin is not None and proc.stdout is not None
            proc.stdin.write(init_msg)
            proc.stdin.flush()
            stdout_data, stderr_data = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            stdout_data, stderr_data = proc.communicate()
            if '"result"' in stdout_data:
                return True, "MCP initialize succeeded (timed out closing stdio)"
            return False, f"Timed out after {timeout}s waiting for MCP initialize"

        for line in stdout_data.splitlines():
            line = line.strip()
            if line.startswith("{") and '"result"' in line:
                parsed = json.loads(line)
                server_info = parsed.get("result", {}).get("serverInfo", {})
                name = server_info.get("name", "unknown")
                ver = server_info.get("version", "")
                return True, f"MCP initialize OK ({name} {ver})".strip()
        snippet = (stderr_data or stdout_data).strip().splitlines()[:1]
        return False, f"No valid MCP initialize response ({snippet[0] if snippet else 'empty output'})"
    except Exception as exc:
        return False, f"Stdio probe failed: {exc}"


def evaluate_integration(
    item: dict[str, Any],
    configured: dict[str, set[str]],
    probe_network: bool,
    probe_stdio: bool,
) -> dict[str, Any]:
    item_id = item["id"]
    short_key = item_id.replace("-mcp", "")
    aliases = {short_key, item_id}
    if item_id == "magic-21st-mcp":
        aliases.add("21st")
    is_configured_agy = bool(aliases & configured["antigravity"])
    is_configured_cc = bool(aliases & configured["claude-code"])

    status = "Available"
    detail = ""
    remediation = ""

    method = item.get("healthCheckMethod", "")
    env_vars = item.get("requiredEnvVars", [])
    missing_env = [v for v in env_vars if not os.environ.get(v)]

    if item["type"] == "native-engine":
        target = ROOT_DIR / method.split(":", 1)[1] if ":" in method else ROOT_DIR / "SKILL.md"
        if target.exists():
            status = "Operational"
            detail = "Native orchestration engine present and ready (0 external dependencies)"
        else:
            status = "Configuration error"
            detail = f"Missing native file: {target.name}"
            remediation = "Reinstall DevForge via scripts/install.ps1"

    elif item["type"] == "skill-reference":
        target = ROOT_DIR / method.split(":", 1)[1] if ":" in method else ROOT_DIR / "SKILL.md"
        if target.exists():
            status = "Operational"
            detail = f"Distilled reference loaded at {target.relative_to(ROOT_DIR).as_posix()}"
        else:
            status = "Configuration error"
            detail = f"Missing reference file: {target.name}"
            remediation = "Reinstall DevForge package"

    elif method.startswith("binary-exists:"):
        binary = method.split(":", 1)[1]
        if shutil.which(binary):
            status = "Available" if not (is_configured_agy or is_configured_cc) else "Installed"
            detail = f"Runtime '{binary}' found on PATH"
            if probe_stdio and item.get("mcpConfig"):
                ok, msg = probe_stdio_mcp(item["mcpConfig"]["command"], item["mcpConfig"]["args"])
                status = "Operational" if ok else "Configuration error"
                detail = msg
        else:
            status = "Missing dependency"
            detail = f"Required runtime '{binary}' is not installed on PATH"
            remediation = "Install uv (https://docs.astral.sh/uv/) to enable Serena MCP; native search fallback stays active"

    elif method.startswith("env-and-npm:"):
        pkg = method.split(":", 1)[1]
        if not shutil.which("npx"):
            status = "Missing dependency"
            detail = "Node.js/npx not found on PATH"
            remediation = "Install Node.js LTS"
        elif missing_env:
            status = "Authentication required" if item.get("defaultProfile") != "optional" else "Optional"
            detail = f"Missing env var(s): {', '.join(missing_env)} (package {pkg}; legacy proxy for 21st MCP)"
            remediation = f"Set {', '.join(missing_env)} or migrate to 21st.dev/mcp; optional fallback: shadcn MCP"
        else:
            status = "Authenticated"
            detail = f"Required env var set for {pkg}"

    elif method.startswith("http-reachability:"):
        url = method.split(":", 1)[1]
        if not probe_network:
            if item.get("authRequired"):
                status = "Authentication required"
                detail = f"Remote endpoint {url} (network probe skipped; use --network)"
                remediation = "Run host OAuth login (e.g., 'claude mcp login <name>' or Antigravity MCP panel)"
            else:
                status = "Available"
                detail = f"Remote endpoint {url} (network probe skipped; use --network)"
        else:
            state, msg = check_http_endpoint(url)
            if state == "auth-required":
                status = "Authentication required"
                detail = msg
                remediation = f"Authenticate via OAuth in your agent client for {item['name']}"
            elif state == "reachable":
                if item.get("authRequired"):
                    status = "Authentication required"
                    detail = f"{msg} — OAuth/token still required for authenticated tool calls"
                    remediation = f"Sign in via host MCP OAuth for {item['name']}"
                else:
                    status = "Available"
                    detail = msg
            else:
                status = "Configuration error"
                detail = f"Endpoint unreachable: {msg}"
                remediation = "Check network/proxy/firewall or use documented fallback"

    elif method.startswith("mcp-stdio-init:"):
        if not shutil.which("npx"):
            status = "Missing dependency"
            detail = "Node.js/npx not found on PATH"
            remediation = "Install Node.js LTS (>= 18)"
        elif probe_stdio and item.get("mcpConfig"):
            ok, msg = probe_stdio_mcp(item["mcpConfig"]["command"], item["mcpConfig"]["args"])
            status = "Operational" if ok else "Configuration error"
            detail = msg
            if not ok:
                remediation = f"Verify '{item['installMethod']}' manually"
        else:
            status = "Installed" if (is_configured_agy or is_configured_cc) else "Available"
            detail = f"Node/npx ready for {item.get('packageSpec')}@{item.get('pinnedVersion') or 'latest'} (use --probe-stdio to verify handshake)"
            remediation = ""

    tier = item.get("capabilityTier", "local-operational")
    if status in ("Missing dependency", "Configuration error") and item.get("fallbackStrategy"):
        display_tier = "Unavailable with fallback"
    elif tier == "local-operational":
        display_tier = "Local and operational"
    elif tier == "public-operational":
        display_tier = "Public and operational"
    elif tier == "optional-auth":
        display_tier = "Optional authentication required"
    elif tier == "unsupported":
        display_tier = "Unsupported"
    else:
        display_tier = tier

    return {
        "number": item["number"],
        "id": item_id,
        "name": item["name"],
        "group": item["group"],
        "capabilityTier": display_tier,
        "fallbackStrategy": item.get("fallbackStrategy", ""),
        "status": status,
        "configuredAntigravity": is_configured_agy,
        "configuredClaudeCode": is_configured_cc,
        "authRequired": item.get("authRequired", False),
        "required": item.get("required", True),
        "detail": detail,
        "remediation": remediation,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="DevForge Integration Health Checker")
    parser.add_argument("--network", action="store_true", help="Probe remote HTTP MCP endpoints")
    parser.add_argument("--probe-stdio", action="store_true", help="Run real MCP stdio initialize probes")
    parser.add_argument("--only", help="Comma-separated integration IDs to probe (for targeted checks)")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    configured = read_configured_servers()
    only_set = {s.strip() for s in args.only.split(",")} if args.only else None

    items = [i for i in registry["integrations"] if not only_set or i["id"] in only_set]
    results = [evaluate_integration(i, configured, args.network, args.probe_stdio) for i in items]

    runtimes = {
        cmd: shutil.which(cmd) or "NOT_FOUND"
        for cmd in ("node", "npm", "npx", "python", "uv", "uvx", "git", "claude", "docker")
    }
    payload = {
        "runtimes": runtimes,
        "integrations": results,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print("DevForge Doctor Report")
        print("=" * 72)
        print("Runtimes:")
        for k, v in runtimes.items():
            mark = "OK" if v != "NOT_FOUND" else "MISSING"
            print(f"  {k:<8} [{mark:<7}] {v}")
        print("\nIntegrations (15) — Operational vs Fallback Tiers:")
        for r in results:
            cfg = []
            if r["configuredAntigravity"]:
                cfg.append("AGY")
            if r["configuredClaudeCode"]:
                cfg.append("CC")
            cfg_str = ",".join(cfg) if cfg else "-"
            print(f"  {r['number']:>2}. {r['name']:<32} [{r['status']:<23}] ({r['capabilityTier']}) cfg={cfg_str}")
            if r.get("fallbackStrategy") and r["status"] != "Operational":
                print(f"      Fallback: {r['fallbackStrategy']}")
            elif r["detail"]:
                print(f"      Detail:   {r['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
