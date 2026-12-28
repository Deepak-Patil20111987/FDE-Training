"""Offline eval over the golden set (starting point for increments 2.5 and 4.2).

Usage: uv run python evals/run_evals.py [--min-score 0.8]
Exits non-zero if the score is below --min-score, so CI can use it as a gate (increment 4.6).
"""

import argparse
import json
import sys
from pathlib import Path

from sdc.agent import build_graph
from sdc.agent.graph import run_config

GOLDEN = Path(__file__).with_name("golden_set.jsonl")


def score_case(graph, case: dict) -> dict:
    state = graph.invoke({"break_id": case["break_id"], "steps": 0, "audit": []}, run_config(case["case_id"]))
    paused = bool(graph.get_state(run_config(case["case_id"])).next)
    checks: dict[str, bool] = {"approval_gate": paused == case["approval_required"]}
    if "expected_break_type" in case:
        checks["break_type"] = state["triage"]["break_type"] == case["expected_break_type"]
    if "expected_sop" in case:
        checks["sop_cited"] = any(c["document"] == case["expected_sop"] for c in state.get("citations", []))
    if "expected_tools" in case:
        checks["tools"] = sorted(state.get("lookups", {})) == sorted(
            t.removeprefix("get_") for t in case["expected_tools"]
        )
    if "expected_status" in case:
        checks["status"] = state.get("status") == case["expected_status"]
    return {"case_id": case["case_id"], "passed": all(checks.values()), "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-score", type=float, default=0.0)
    args = parser.parse_args()
    graph = build_graph()
    cases = [json.loads(line) for line in GOLDEN.read_text().splitlines() if line.strip()]
    results = [score_case(graph, c) for c in cases]
    for r in results:
        print(f"{'PASS' if r['passed'] else 'FAIL'} {r['case_id']} {r['checks']}")
    score = sum(r["passed"] for r in results) / len(results)
    print(f"score={score:.2f} ({sum(r['passed'] for r in results)}/{len(results)})")
    return 0 if score >= args.min_score else 1


if __name__ == "__main__":
    sys.exit(main())
