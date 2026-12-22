import pytest
from src.planner import PlannerAgent
from src.scheduler import DAGScheduler, DAGCycleError
from src.schemas import DAGPlan, TaskNode, SubagentSpec, TaskResult


def test_parallel_waves_and_deps():
    plan = PlannerAgent().plan("Demo task")
    scheduler = DAGScheduler()
    results, waves = scheduler.run(plan)

    assert waves[0] == ["T1"]
    assert set(waves[1]) == {"T2", "T3"}
    assert all(r.status == "completed" for r in results.values())


def test_cycle_detection():
    spec = SubagentSpec(name="w", system_prompt="p", tools=[])
    bad_plan = DAGPlan(
        user_task="bad",
        nodes=[
            TaskNode(id="A", description="a", deps=["B"], subagent=spec),
            TaskNode(id="B", description="b", deps=["A"], subagent=spec),
        ],
    )
    with pytest.raises(DAGCycleError):
        DAGScheduler().validate(bad_plan)


def test_retry_recovery():
    calls = {"count": 0}

    def flaky_worker(node: TaskNode, attempt: int) -> TaskResult:
        calls["count"] += 1
        if attempt == 1:
            raise RuntimeError("transient error")
        return TaskResult(
            task_id=node.id,
            subagent_name=node.subagent.name,
            status="completed",
            attempts=attempt,
            output="ok",
        )

    plan = DAGPlan(
        user_task="retry",
        nodes=[
            TaskNode(
                id="T1",
                description="flaky",
                deps=[],
                max_retries=1,
                subagent=SubagentSpec(name="w", system_prompt="p", tools=[]),
            )
        ],
    )
    results, _ = DAGScheduler(worker_fn=flaky_worker).run(plan)
    assert results["T1"].status == "completed"
    assert results["T1"].attempts == 2
