from __future__ import annotations
import json
import sys
from pathlib import Path
from src.planner import PlannerAgent
from src.scheduler import DAGScheduler
from src.verifier import verify_and_merge


def main() -> None:
    user_task = (
        " ".join(sys.argv[1:])
        if len(sys.argv) > 1
        else "Build a REST API with a simple frontend and unit tests"
    )

    planner = PlannerAgent()
    plan = planner.plan(user_task)

    scheduler = DAGScheduler()
    results, waves = scheduler.run(plan)
    summary = verify_and_merge(plan, results)

    trace = {
        "user_task": user_task,
        "execution_waves": waves,
        "generated_subagents": [n.model_dump() for n in plan.nodes],
        "results": {k: v.model_dump() for k, v in results.items()},
        "verification": summary,
    }

    trace_path = Path("traces/latest_trace.json")
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    trace_path.write_text(json.dumps(trace, indent=2), encoding="utf-8")

    print(f"Task: {user_task}")
    print(f"Execution Waves: {waves}")
    print(f"Verified: {summary['verified']} ({summary['completed_count']}/{summary['total_tasks']})")
    print(f"Trace saved to: {trace_path}")


if __name__ == "__main__":
    main()
