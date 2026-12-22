# DAG Coding Agent

A dynamic multi-agent coding framework where a **Planner Agent** designs its own team at runtime: it plans a **Directed Acyclic Graph (DAG)**, writes a tailored `SubagentSpec` for every task node, and delegates each ready task to its matching worker in dependency order.

Instead of a static `subagents=[...]` list chosen before the task is known, the team is invented specifically for the user's request.

## Architecture

```mermaid
flowchart LR
    A[User Task] --> B[Planner Agent]
    B --> C[DAG + Team Spec]
    C --> D[Scheduler]
    D -->|delegate ready tasks| E[Dynamic Subagents]
    E -->|results| F[Verify + Merge]
    F --> G[Final Result]
```

## DAG Execution Rules

- **`deps`**: A task runs only after all of its dependencies finish.
- **`parallel`**: Independent branches execute concurrently.
- **`recover`**: Retry a failed node or ask the planner to repair the DAG.

## Repository Structure

```text
dag-coding-agent/
├── README.md
├── docs/
│   └── design.md              # Full architecture & recovery design doc
├── src/
│   ├── __init__.py
│   ├── schemas.py             # Pydantic models for SubagentSpec, TaskNode, DAGPlan
│   ├── planner.py             # Planner agent (mock + extensible LLM hook)
│   ├── scheduler.py           # Dependency resolver, parallel runner, retry/repair loop
│   ├── worker.py              # Executes a subagent spec with assigned tools/prompt
│   ├── verifier.py            # Verifies worker outputs and merges final result
│   └── main.py                # CLI demo entrypoint
├── traces/
│   └── sample_trace.json      # Saved trace of generated subagents and DAG order
├── tests/
│   └── test_scheduler.py      # Unit tests for deps, parallel execution, and recovery
├── .env.example
├── .gitignore
└── requirements.txt
```

## Quickstart

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Run the demo (Mock mode - no API key required)
python -m src.main "Build a REST API with a simple frontend and unit tests"

# Run tests
pytest -v
```

## Deliverables Included

1. **Design Doc**: [`docs/design.md`](docs/design.md)
2. **Working Demo**: [`src/main.py`](src/main.py)
3. **Execution Trace**: Generated on every run at `traces/latest_trace.json` (plus example [`traces/sample_trace.json`](traces/sample_trace.json))


## team members
1. maram mohab 
2. sarah ahmed
