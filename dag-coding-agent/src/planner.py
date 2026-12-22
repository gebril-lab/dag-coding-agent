from __future__ import annotations
from src.schemas import DAGPlan, TaskNode, SubagentSpec


class PlannerAgent:
    """
    Plans a DAG and generates a tailored SubagentSpec for every task node at runtime.
    Runs in deterministic mock mode by default so the repo works out-of-the-box
    without requiring an API key.
    """

    def plan(self, user_task: str) -> DAGPlan:
        nodes = [
            TaskNode(
                id="T1",
                description=f"Design and implement backend API for: {user_task}",
                deps=[],
                subagent=SubagentSpec(
                    name="api-worker",
                    system_prompt="You are a careful backend engineer specializing in clean REST APIs.",
                    tools=["read_file", "write_file", "run_tests"],
                    model="fast-model",
                ),
            ),
            TaskNode(
                id="T2",
                description=f"Build frontend UI integrating with T1 for: {user_task}",
                deps=["T1"],
                subagent=SubagentSpec(
                    name="frontend-worker",
                    system_prompt="You are a pragmatic frontend engineer focused on responsive, accessible UI.",
                    tools=["read_file", "write_file"],
                    model="fast-model",
                ),
            ),
            TaskNode(
                id="T3",
                description=f"Write unit and integration tests covering T1 for: {user_task}",
                deps=["T1"],
                subagent=SubagentSpec(
                    name="test-worker",
                    system_prompt="You are a QA automation engineer who writes thorough, deterministic tests.",
                    tools=["read_file", "write_file", "run_tests"],
                    model="fast-model",
                ),
            ),
        ]
        return DAGPlan(user_task=user_task, nodes=nodes)

    def repair_dag(self, plan: DAGPlan, failed_task_id: str, error: str) -> DAGPlan:
        """Simple recovery hook: returns a fallback node spec for the failed task."""
        updated_nodes = []
        for node in plan.nodes:
            if node.id == failed_task_id:
                repaired = node.model_copy(deep=True)
                repaired.subagent.system_prompt += f" (Recovered after error: {error})"
                repaired.max_retries += 1
                updated_nodes.append(repaired)
            else:
                updated_nodes.append(node)
        return DAGPlan(user_task=plan.user_task, nodes=updated_nodes)
