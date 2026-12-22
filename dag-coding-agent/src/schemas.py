from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class SubagentSpec(BaseModel):
    name: str
    system_prompt: str
    tools: List[str] = Field(default_factory=list)
    model: str = "fast-model"


class TaskNode(BaseModel):
    id: str
    description: str
    deps: List[str] = Field(default_factory=list)
    subagent: SubagentSpec
    max_retries: int = 1


class DAGPlan(BaseModel):
    user_task: str
    nodes: List[TaskNode]

    def node_map(self) -> Dict[str, TaskNode]:
        return {node.id: node for node in self.nodes}


class TaskResult(BaseModel):
    task_id: str
    subagent_name: str
    status: str  # "completed" | "failed"
    attempts: int
    output: str
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
