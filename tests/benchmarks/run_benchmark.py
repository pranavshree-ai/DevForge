#!/usr/bin/env python3
"""DevForge Reproducible Benchmark Harness.

Evaluates:
1. Deterministic router dry-run across all 10 benchmark tasks (always executable locally).
2. Records structured baseline vs DevForge comparison templates WITHOUT fabricating
   LLM execution results. Live agent runs require --execute-claude (opt-in) in a
   sandboxed fixture repo.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import router  # noqa: E402

TASKS_PATH = Path(__file__).resolve().parent / "tasks.json"
DEFAULT_OUT = Path(__file__).resolve().parent / "results-routing.json"


def run_routing_eval() -> dict:
    spec = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
    rows = []
    mode_matches = 0
    total_selected = 0
    total_available = 15

    t0 = time.perf_counter()
    for task in spec["tasks"]:
        t_task = time.perf_counter()
        res = router.route_task(task["prompt"])
        elapsed_ms = (time.perf_counter() - t_task) * 1000.0
        matched = res["mode"] == task["expectedMode"]
        if matched:
            mode_matches += 1
        total_selected += res["selectedCount"]
        rows.append({
            "id": task["id"],
            "title": task["title"],
            "expectedMode": task["expectedMode"],
            "actualMode": res["mode"],
            "modeMatched": matched,
            "selectedTools": res["primaryTools"],
            "optionalTools": res["optionalTools"],
            "referencesToLoad": res["referencesToLoad"],
            "routingLatencyMs": round(elapsed_ms, 3),
            "liveAgentRun": "NOT_EXECUTED (run manually in a target fixture project with/without DevForge)",
        })
    total_ms = (time.perf_counter() - t0) * 1000.0

    return {
        "suite": spec["suite"],
        "kind": "deterministic-routing-eval",
        "executedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": {
            "taskCount": len(rows),
            "modeAccuracy": f"{mode_matches}/{len(rows)}",
            "avgPrimaryToolsSelected": round(total_selected / len(rows), 2),
            "totalRegistryIntegrations": total_available,
            "totalRoutingTimeMs": round(total_ms, 3),
            "liveA_B_AgentRuns": "NOT_EXECUTED",
        },
        "tasks": rows,
        "visualQualityRubric": {
            "0-3": "Broken layout, overflow, missing states, or generic AI clutter",
            "4-6": "Functional but inconsistent tokens, weak hierarchy, or incomplete responsive behavior",
            "7-8": "Clean hierarchy, consistent tokens, responsive across key viewports, accessible states",
            "9-10": "Distinctive domain-appropriate craft, zero console/network errors, verified at 390-1920px",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="DevForge Benchmark Runner")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Output JSON path")
    args = parser.parse_args()

    report = run_routing_eval()
    out_path = Path(args.out)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    s = report["summary"]
    print(f"Benchmark Routing Eval: {s['modeAccuracy']} mode matches | avg {s['avgPrimaryToolsSelected']}/{s['totalRegistryIntegrations']} primary tools | {s['totalRoutingTimeMs']} ms")
    print(f"Live A/B Agent Runs: {s['liveA_B_AgentRuns']}")
    print(f"Saved: {out_path}")
    return 0 if s["modeAccuracy"].split("/")[0] == s["modeAccuracy"].split("/")[1] else 1


if __name__ == "__main__":
    raise SystemExit(main())
