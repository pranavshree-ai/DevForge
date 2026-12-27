#!/usr/bin/env python3
"""Live MCP Stdio Handshake, Capability Discovery & Safe Tool Invocation Verifier.

Performs the full MCP lifecycle over stdio:
  1. initialize
  2. notifications/initialized
  3. tools/list
  4. One safe, read-only / non-destructive tools/call (when configured)

Never treats HTTP 401/405 as Operational.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
from typing import Any


def read_json_line(proc: subprocess.Popen[str], target_id: int, timeout: float) -> dict[str, Any] | None:
    """Read stdout lines until JSON-RPC response with target_id arrives."""
    result: dict[str, Any] = {}
    done = threading.Event()

    def _reader() -> None:
        assert proc.stdout is not None
        while True:
            line = proc.stdout.readline()
            if not line:
                break
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                msg = json.loads(line)
            except Exception:
                continue
            if msg.get("id") == target_id:
                result["msg"] = msg
                done.set()
                return

    t = threading.Thread(target=_reader, daemon=True)
    t.start()
    t.join(timeout=timeout)
    return result.get("msg")


def send_msg(proc: subprocess.Popen[str], obj: dict[str, Any]) -> None:
    assert proc.stdin is not None
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def verify_server(
    name: str,
    command: str,
    args: list[str],
    safe_call: tuple[str, dict[str, Any]] | None = None,
    timeout: float = 45.0,
) -> dict[str, Any]:
    resolved = shutil.which(command)
    if not resolved:
        return {"server": name, "status": "Missing dependency", "error": f"Binary not found: {command}"}

    t0 = time.perf_counter()
    proc: subprocess.Popen[str] | None = None
    try:
        proc = subprocess.Popen(
            [resolved, *args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        # 1. initialize
        send_msg(proc, {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "devforge-live-verifier", "version": "1.1.0"},
            },
        })
        init_resp = read_json_line(proc, 1, timeout=timeout)
        if not init_resp or "result" not in init_resp:
            return {
                "server": name,
                "status": "Failed",
                "error": f"initialize failed/timed out ({init_resp})",
                "elapsedS": round(time.perf_counter() - t0, 2),
            }
        server_info = init_resp["result"].get("serverInfo", {})

        # 2. notifications/initialized
        send_msg(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        # 3. tools/list
        send_msg(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tools_resp = read_json_line(proc, 2, timeout=20.0)
        tools = []
        if tools_resp and "result" in tools_resp:
            tools = [t.get("name", "") for t in tools_resp["result"].get("tools", [])]

        call_result: dict[str, Any] = {"executed": False}
        if safe_call and safe_call[0] in tools:
            tool_name, tool_args = safe_call
            send_msg(proc, {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": tool_args},
            })
            c_resp = read_json_line(proc, 3, timeout=30.0)
            if c_resp and "result" in c_resp:
                content = c_resp["result"].get("content", [])
                preview = ""
                if content and isinstance(content[0], dict):
                    preview = str(content[0].get("text", ""))[:220].replace("\n", " ")
                call_result = {
                    "executed": True,
                    "tool": tool_name,
                    "isError": bool(c_resp["result"].get("isError", False)),
                    "preview": preview,
                }
            else:
                call_result = {"executed": True, "tool": tool_name, "isError": True, "preview": str(c_resp)[:220]}

        return {
            "server": name,
            "status": "Operational" if tools and (not safe_call or (call_result.get("executed") and not call_result.get("isError"))) else "Partially operational",
            "serverInfo": server_info,
            "toolCount": len(tools),
            "toolsSample": tools[:12],
            "safeToolCall": call_result,
            "elapsedS": round(time.perf_counter() - t0, 2),
        }
    except Exception as exc:
        return {"server": name, "status": "Failed", "error": str(exc), "elapsedS": round(time.perf_counter() - t0, 2)}
    finally:
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass


DEFAULT_SPECS: dict[str, tuple[str, list[str], tuple[str, dict[str, Any]] | None]] = {
    "context7": ("npx", ["-y", "@upstash/context7-mcp@4.9.15"], ("resolve-library-id", {"libraryName": "react", "query": "React hooks"})),
    "shadcn": ("npx", ["-y", "shadcn@4.24.1", "mcp"], ("get_project_registries", {})),
    "playwright": ("npx", ["-y", "@playwright/mcp@0.0.88", "--headless"], ("browser_navigate", {"url": "data:text/html,<h1>DevForge</h1>"})),
    "chrome-devtools": ("npx", ["-y", "chrome-devtools-mcp@1.17.0", "--headless"], ("list_pages", {})),
    "serena": ("uvx", ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server"], None),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify MCP stdio servers live")
    parser.add_argument("--only", help="Comma-separated server names")
    parser.add_argument("--timeout", type=float, default=45.0)
    args = parser.parse_args()

    keys = [k.strip() for k in args.only.split(",")] if args.only else list(DEFAULT_SPECS.keys())
    results = []
    for k in keys:
        if k not in DEFAULT_SPECS:
            continue
        cmd, cmd_args, safe_call = DEFAULT_SPECS[k]
        results.append(verify_server(k, cmd, cmd_args, safe_call, timeout=args.timeout))
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
