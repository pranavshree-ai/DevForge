# DevForge Benchmark Suite

Contains 10 reproducible tasks covering FAST, BUILD, and PRODUCTION workflows (`tasks.json`) and a runner (`run_benchmark.py`).

## What Is Measured

- **Deterministic Routing Evaluation** (automated): mode accuracy, smallest-sufficient tool ratio (`selected / 15`), and routing latency.
- **Live A/B Agent Metrics** (manual harness template; never fabricated):
  - Time to first meaningful edit (`ttfe_ms`)
  - Total execution time (`total_execution_time_s`)
  - Tool call count
  - Estimated context tokens
  - Task completion rate & test pass rate
  - Regression rate
  - Visual quality score (`0-10` rubric embedded in `run_benchmark.py`)
  - Security findings count

## Running

```powershell
python .\tests\benchmarks\run_benchmark.py
```

For live A/B comparison against a real codebase, clone a fixture repo twice (baseline without DevForge vs installed DevForge), run each prompt from `tasks.json` in a fresh Antigravity or Claude Code session, and record real measurements.
