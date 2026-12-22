# Design Document: DAG Coding Agent

## 1. Goal

Replace fixed, pre-configured subagent teams (`subagents=[...]`) with a **dynamic team planner** that inspects the coding task, constructs a **Directed Acyclic Graph (DAG)** of subtasks, and generates a specialized `SubagentSpec` for each node at runtime.

## 2. Core Data Schemas

Each generated subagent follows this JSON contract:

```json
{
  "name": "api-worker",
  "system_prompt": "You are a careful backend engineer...",
  "tools": ["read_file", "write_file", "run_tests"],
  "model": "fast-model"
}
```

Each `TaskNode` wraps:
- `id`: Unique task identifier (e.g., `T1`, `T2`, `T3`)
- `description`: What the task must accomplish
- `deps`: List of upstream task IDs that must succeed first
- `subagent`: The generated `SubagentSpec`
- `max_retries`: Retry budget before escalating to DAG repair

## 3. Execution Semantics

1. **Validation**: Before running, the scheduler verifies that all dependency IDs exist and detects cycles via topological check.
2. **Dependency Order (`deps`)**: Only nodes whose `deps` are all in `completed` become ready.
3. **Parallelism (`parallel`)**: Ready nodes are dispatched concurrently using `ThreadPoolExecutor`.
4. **Recovery (`recover`)**:
   - Transient failures retry up to `max_retries`.
   - Persistent failures can trigger `planner.repair_dag(...)` to substitute or fix the failed node.
5. **Verify & Merge**: The `Verifier` validates all node outputs and merges them into the final artifact.

## 4. Observability (Traces)

Every run emits a JSON trace recording:
- Original user task
- Generated DAG and subagent specs
- Execution waves (showing parallel groups)
- Per-task status, attempts, and output summary
