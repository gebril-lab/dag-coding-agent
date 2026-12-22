from __future__ import annotations
from typing import Dict, Any
from src.schemas import DAGPlan, TaskResult


def verify_and_merge(plan: DAGPlan, results: Dict[str, TaskResult]) -> Dict[str, Any]:
    all_completed = all(
        node.id in results and results[node.id].status == "completed"
        for node in plan.nodes
    )
    merged_outputs = [
        results[node.id].output for node in plan.nodes if node.id in results
    ]
    return {
        "verified": all_completed,
        "completed_count": sum(1 for r in results.values() if r.status == "completed"),
        "total_tasks": len(plan.nodes),
        "merged_summary": "\n".join(merged_outputs),
    }
