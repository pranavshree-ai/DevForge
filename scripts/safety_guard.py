#!/usr/bin/env python3
"""DevForge Hardened PreToolUse Safety Gate (v1.1.0).

Zero external dependencies (Python 3.9+ stdlib).
Supports both Google Antigravity and Anthropic Claude Code hook contracts.

Security policy:
- Malformed, empty, non-object, or unexpected hook payloads NEVER fail open
  to silent execution; they return "ask" so the user confirms before a
  privileged command executes.
- Low-risk, valid development commands return allow cleanly with minimal latency.
- High-risk, destructive, production, or supply-chain-risk commands return "ask"
  (or "deny" for catastrophic root wipes).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

# Hard-deny catastrophic patterns that have no legitimate routine dev use
DENY_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)\s+(/\s*$|/\*|~\s*$|/home\s*$|\$HOME\s*$)", re.I), "Catastrophic recursive root/home deletion denied."),
    (re.compile(r"\bFormat-Volume\b|\bformat\s+[a-z]:\s*/q\b", re.I), "Disk formatting command denied."),
    (re.compile(r"\bdd\b.*\bof=/dev/(sd|nvme|vd|disk)[a-z0-9]*\b", re.I), "Raw block device overwrite denied."),
]

# Require explicit user confirmation ("ask")
ASK_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bgit\s+push\b.*(--force\b|-f\b|--force-with-lease\b)", re.I), "Force-pushing a repository requires explicit authorization."),
    (re.compile(r"\bgit\s+reset\s+--hard\b", re.I), "Hard git reset discards uncommitted work; confirm first."),
    (re.compile(r"\bgit\s+clean\b.*-[a-z]*f[a-z]*d", re.I), "git clean -fd permanently removes untracked files/directories; confirm first."),
    (re.compile(r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+TABLE)\b", re.I), "Destructive SQL operation requires explicit authorization."),
    (re.compile(r"\bDELETE\s+FROM\s+[a-zA-Z0-9_.\"`\[\]]+\s*(;|$)", re.I), "Unfiltered SQL DELETE without WHERE clause requires explicit authorization."),
    (re.compile(r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)\s+(/|~|\$HOME)(\s|$|/)", re.I), "Recursive deletion targeting root or home requires confirmation."),
    (re.compile(r"\bRemove-Item\b.*(-Recurse|-r\b).*(-Force|-fo\b).*([a-z]:\\(\s|$|\*)|\$env:USERPROFILE(\s|$|\\\*))", re.I), "Recursive forced Windows deletion targeting drive root or user profile requires confirmation."),
    (re.compile(r"\bdel\b.*(/s|/q).*[a-z]:\\", re.I), "Recursive Windows del targeting root path requires confirmation."),
    (re.compile(r"\bvercel\b.*(\s--prod\b|\bdeploy\b.*--prod\b)", re.I), "Production deployment requires explicit authorization."),
    (re.compile(r"\bsupabase\s+db\s+push\b.*(--linked|--db-url)", re.I), "Remote database migration push requires explicit authorization."),
    (re.compile(r"\bterraform\s+(destroy|apply\s+-auto-approve)\b", re.I), "Irreversible/auto-approved Terraform change requires explicit authorization."),
    (re.compile(r"\bkubectl\s+delete\s+(namespace|ns|clusterrole|all)\b", re.I), "Destructive Kubernetes deletion requires explicit authorization."),
    (re.compile(r"\baws\s+s3\s+(rm|rb)\b.*(--recursive|--force)", re.I), "Destructive S3 bucket/object removal requires explicit authorization."),
    (re.compile(r"\bdocker\s+system\s+prune\b.*(-a|--all|--volumes)", re.I), "Docker prune with -a/--volumes deletes images/data; confirm first."),
    (re.compile(r"\b(curl|wget)\b[^|]*\|\s*(sh|bash|zsh|pwsh|powershell)\b", re.I), "Piping remote scripts directly into a shell is unsafe; review first."),
    (re.compile(r"\b(irm|Invoke-RestMethod|iwr|Invoke-WebRequest)\b[^|]*\|\s*(iex|Invoke-Expression)\b", re.I), "Piping remote PowerShell directly to Invoke-Expression is unsafe; review first."),
    (re.compile(r"\b(type|cat|Get-Content)\b.*(\.env|id_rsa|id_ed25519|credentials).*(\|\s*(curl|wget|iwr|Invoke-WebRequest))", re.I), "Potential secret exfiltration command requires authorization."),
]


def emit_decision(agent: str, decision: str, reason: str | None = None) -> None:
    """Emit strict contract JSON for the target agent."""
    if agent == "antigravity":
        payload: dict[str, Any] = {"decision": decision}
        if reason:
            payload["reason"] = f"[DevForge Safety Gate] {reason}"
        print(json.dumps(payload))
        return

    # claude-code PreToolUse contract
    if decision in ("ask", "deny"):
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": decision,
                "permissionDecisionReason": f"[DevForge Safety Gate] {reason or 'Confirmation required.'}",
            }
        }))
    else:
        print("{}")


def parse_command(raw: str, agent: str) -> tuple[str | None, str | None]:
    """Return (command_string, error_reason). Never silently treats corrupt payloads as safe."""
    if not raw or not raw.strip():
        return None, "Empty PreToolUse payload; confirmation required."
    try:
        payload = json.loads(raw)
    except Exception:
        return None, "Malformed JSON in PreToolUse payload; confirmation required."
    if not isinstance(payload, dict):
        return None, "Unexpected non-object PreToolUse payload; confirmation required."

    if agent == "antigravity":
        tc = payload.get("toolCall")
        if not isinstance(tc, dict):
            return None, "Missing toolCall object in Antigravity hook payload; confirmation required."
        tool_name = str(tc.get("name") or "")
        if tool_name and tool_name != "run_command":
            return "", None
        args = tc.get("args")
        if not isinstance(args, dict):
            return None, "Missing toolCall.args object in Antigravity hook payload; confirmation required."
        cmd = args.get("CommandLine")
        if cmd is None:
            cmd = args.get("command")
        if not isinstance(cmd, str):
            return None, "Missing CommandLine string in Antigravity run_command payload; confirmation required."
        return cmd, None

    # claude-code
    tool_name = str(payload.get("tool_name") or "")
    if tool_name and tool_name not in ("Bash", "PowerShell"):
        return "", None
    ti = payload.get("tool_input")
    if not isinstance(ti, dict):
        return None, "Missing tool_input object in Claude Code hook payload; confirmation required."
    cmd = ti.get("command")
    if not isinstance(cmd, str):
        return None, "Missing command string in Claude Code tool_input payload; confirmation required."
    return cmd, None


def evaluate_command(cmd: str) -> tuple[str, str | None]:
    for pat, reason in DENY_PATTERNS:
        if pat.search(cmd):
            return "deny", reason
    for pat, reason in ASK_PATTERNS:
        if pat.search(cmd):
            return "ask", reason
    return "allow", None


def main() -> int:
    parser = argparse.ArgumentParser(description="DevForge Hardened Safety Guard Hook")
    parser.add_argument("--agent", choices=["antigravity", "claude-code"], default="antigravity")
    args = parser.parse_args()

    try:
        raw = sys.stdin.read()
    except Exception:
        emit_decision(args.agent, "ask", "Unable to read hook stdin; confirmation required.")
        return 0

    cmd, err = parse_command(raw, args.agent)
    if err is not None:
        emit_decision(args.agent, "ask", err)
        return 0

    decision, reason = evaluate_command(cmd or "")
    emit_decision(args.agent, decision, reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
