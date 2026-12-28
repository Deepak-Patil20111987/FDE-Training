"""Typed agent state (increment 2.6)."""

import operator
from typing import Annotated, Any, Literal, TypedDict

Status = Literal[
    "running", "awaiting_approval", "approved", "rejected", "escalated", "budget_exceeded", "done"
]


class AgentState(TypedDict, total=False):
    break_id: str
    break_record: dict[str, Any]
    triage: dict[str, Any]
    extracted: dict[str, Any]
    citations: list[dict[str, Any]]
    lookups: dict[str, Any]
    proposal: str
    draft_message: str
    approval: dict[str, Any]
    status: Status
    steps: int
    # Each node appends here; the operator.add reducer concatenates the lists.
    audit: Annotated[list[dict[str, Any]], operator.add]
