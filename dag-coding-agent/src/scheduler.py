from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Dict, List, Set, Tuple
from src.schemas import DAGPlan, TaskNode, TaskResult
from src.worker import run_worker


class DAGCycleError(ValueError):
    pass


class DAGScheduler:
    def __init__(
        self,
        worker_fn: Callable[[TaskNode, int], TaskResult] | None = None,
        max_workers: int = 4,
    ):
        self.worker_fn = worker_fn or (lambda node, attempt: run_worker(node, attempt=attempt))
        self.max_workers = max_workers

    def validate(self, plan: DAGPlan) -> None:
        node_ids = {n.id for n in plan.nodes}
        for node in plan.nodes:
            for dep in node.deps:
                if dep not in node_ids:
                    raise ValueError(f"Task {node.id} depends on unknown task {dep}")

        # Cycle detection via Kahn's algorithm
        in_degree = {n.id: len(n.deps) for n in plan.nodes}
        children: Dict[str, List[str]] = {n.id: [] for n in plan.nodes}
        for n in plan.nodes:
            for d in n.deps:
                children[d].append(n.id)

        queue = [nid for nid, deg in in_degree.items() if deg == 0]
        visited = 0
        while queue:
            cur = queue.pop(0)
            visited += 1
            for ch in children[cur]:
                in_degree[ch] -= 1
                if in_degree[ch] == 0:
                    queue.append(ch)

        if visited != len(plan.nodes):
            raise DAGCycleError("DAG contains a cycle and cannot be executed.")

    def _execute_with_retry(self, node: TaskNode) -> TaskResult:
        last_error = None
        for attempt in range(1, node.max_retries + 2):
            try:
                result = self.worker_fn(node, attempt)
                if result.status == "completed":
                    return result
                last_error = result.error or "Worker returned failed status"
            except Exception as exc:
                last_error = str(exc)

        return TaskResult(
            task_id=node.id,
            subagent_name=node.subagent.name,
            status="failed",
            attempts=node.max_retries + 1,
            output="",
            error=last_error,
        )

    def run(self, plan: DAGPlan) -> Tuple[Dict[str, TaskResult], List[List[str]]]:
        self.validate(plan)
        node_map = plan.node_map()
        completed: Set[str] = set()
        failed: Set[str] = set()
        results: Dict[str, TaskResult] = {}
        waves: List[List[str]] = []

        while len(completed) + len(failed) < len(plan.nodes):
            ready = [
                n for n in plan.nodes
                if n.id not in completed
                and n.id not in failed
                and all(d in completed for d in n.deps)
            ]
            if not ready:
                break

            waves.append([n.id for n in ready])
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                future_map = {
                    executor.submit(self._execute_with_retry, node): node
                    for node in ready
                }
                for future in as_completed(future_map):
                    res = future.result()
                    results[res.task_id] = res
                    if res.status == "completed":
                        completed.add(res.task_id)
                    else:
                        failed.add(res.task_id)

        return results, waves
