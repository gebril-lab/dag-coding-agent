from __future__ import annotations
import time
from src.schemas import TaskNode, TaskResult


def run_worker(node: TaskNode, attempt: int = 1, simulate_delay: float = 0.1) -> TaskResult:
    """Executes a single dynamic subagent task."""
    time.sleep(simulate_delay)
    output = (
        f"[{node.subagent.name} | {node.subagent.model}] Completed {node.id}: "
        f"{node.description} using tools={node.subagent.tools}"
    )
    return TaskResult(
        task_id=node.id,
        subagent_name=node.subagent.name,
        status="completed",
        attempts=attempt,
        output=output,
        metadata={"tools": node.subagent.tools, "model": node.subagent.model},
    )
