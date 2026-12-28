"""HTTP API for the ops console.

Run locally: uv run uvicorn sdc.api.app:app --reload
"""

import uuid
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from pydantic import BaseModel

from sdc import __version__
from sdc.agent import AgentDeps, build_graph
from sdc.agent.graph import run_config
from sdc.config import get_settings
from sdc.data import load_breaks
from sdc.models import ApprovalDecision, TradeBreak


class RunView(BaseModel):
    thread_id: str
    status: str
    break_id: str
    triage: dict[str, Any] | None = None
    proposal: str | None = None
    draft_message: str | None = None
    citations: list[dict[str, Any]] = []
    audit: list[dict[str, Any]] = []


def create_app(deps: AgentDeps | None = None) -> FastAPI:
    app = FastAPI(title="Settlement Desk Copilot", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    graph = build_graph(deps)

    def view(thread_id: str) -> RunView:
        snapshot = graph.get_state(run_config(thread_id))
        values = snapshot.values
        if not values:
            raise HTTPException(404, f"run {thread_id} not found")
        status = "awaiting_approval" if snapshot.next else values.get("status", "done")
        return RunView(thread_id=thread_id, **{**values, "status": status})

    def invoke(thread_id: str, payload: Any) -> RunView:
        try:
            graph.invoke(payload, run_config(thread_id))
        except GraphRecursionError:
            graph.update_state(run_config(thread_id), {"status": "budget_exceeded"})
        return view(thread_id)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/api/breaks")
    def list_breaks() -> list[TradeBreak]:
        return list(load_breaks().values())

    @app.post("/api/breaks/{break_id}/runs")
    def start_run(break_id: str) -> RunView:
        if break_id not in load_breaks():
            raise HTTPException(404, f"break {break_id} not found")
        return invoke(str(uuid.uuid4()), {"break_id": break_id, "steps": 0, "audit": []})

    @app.get("/api/runs/{thread_id}")
    def get_run(thread_id: str) -> RunView:
        return view(thread_id)

    @app.post("/api/runs/{thread_id}/decision")
    def decide(thread_id: str, decision: ApprovalDecision) -> RunView:
        if view(thread_id).status != "awaiting_approval":
            raise HTTPException(409, "run is not waiting for approval")
        return invoke(thread_id, Command(resume=decision.model_dump()))

    return app


app = create_app()
