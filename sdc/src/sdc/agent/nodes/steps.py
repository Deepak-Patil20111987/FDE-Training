"""Node implementations for agent v1.

These are deliberately simple placeholders that run without AWS. Replace them one increment at a
time: Bedrock triage (2.1), Textract/Bedrock extraction, the Knowledge Base (2.3), and MCP tools (2.7).
"""

from collections.abc import Callable
from typing import Any

from langgraph.types import interrupt

from sdc.agent.state import AgentState
from sdc.models import BreakType, TradeBreak


def _step(state: AgentState, node: str, **detail: Any) -> dict[str, Any]:
    return {"steps": state.get("steps", 0) + 1, "audit": [{"node": node, **detail}]}


def intake(state: AgentState, load_break: Callable[[str], TradeBreak]) -> dict[str, Any]:
    brk = load_break(state["break_id"])
    return {"break_record": brk.model_dump(mode="json"), "status": "running", **_step(state, "intake")}


def classify(state: AgentState, triage: Callable[[TradeBreak], dict[str, Any]]) -> dict[str, Any]:
    result = triage(TradeBreak(**state["break_record"]))
    return {"triage": result, **_step(state, "classify", break_type=result["break_type"])}


def extract(state: AgentState) -> dict[str, Any]:
    # TODO: extract fields from confirmations/emails with Textract or Bedrock.
    brk = state["break_record"]
    return {
        "extracted": {"trade_id": brk["trade_id"], "counterparty_id": brk["counterparty_id"]},
        **_step(state, "extract"),
    }


def retrieve_sop(state: AgentState, retrieve: Callable[[str], list[dict[str, Any]]]) -> dict[str, Any]:
    query = f"{state['triage']['break_type'].replace('_', ' ')} {state['break_record']['description']}"
    citations = retrieve(query)
    return {"citations": citations, **_step(state, "retrieve_sop", hits=len(citations))}


def lookup(state: AgentState, tools: dict[str, Callable[..., dict[str, Any]]]) -> dict[str, Any]:
    ex = state["extracted"]
    lookups = {
        "trade": tools["get_trade"](trade_id=ex["trade_id"]),
        "ssi": tools["get_ssi"](counterparty_id=ex["counterparty_id"]),
    }
    return {"lookups": lookups, **_step(state, "lookup", tools=list(lookups))}


def propose(state: AgentState) -> dict[str, Any]:
    # TODO: generate the proposal and draft message with Bedrock, grounded in citations and lookups.
    bt = state["triage"]["break_type"]
    sop = state["citations"][0] if state.get("citations") else None
    ref = f" (per {sop['document']} § {sop['section']})" if sop else ""
    proposal = f"Resolve {BreakType(bt).name.replace('_', ' ').lower()}: {state['triage']['next_step']}{ref}"
    draft = (
        f"Dear counterparty operations,\n\nRegarding trade {state['extracted']['trade_id']}, "
        f"our records indicate a {bt.replace('_', ' ')}. Please review and confirm.\n\nKind regards,\n"
        "Northbridge Securities Settlement Operations"
    )
    return {"proposal": proposal, "draft_message": draft, **_step(state, "propose")}


def escalate(state: AgentState) -> dict[str, Any]:
    return {"status": "escalated", **_step(state, "escalate", reason="low confidence")}


def approve(state: AgentState) -> dict[str, Any]:
    """Pause the graph until an analyst decides (increment 2.8)."""
    decision = interrupt({"proposal": state["proposal"], "draft_message": state["draft_message"]})
    update: dict[str, Any] = {"approval": decision}
    if decision["decision"] == "edit" and decision.get("edited_message"):
        update["draft_message"] = decision["edited_message"]
    update["status"] = "rejected" if decision["decision"] == "reject" else "approved"
    return {
        **update,
        **_step(state, "approve", decision=decision["decision"], reviewer=decision.get("reviewer")),
    }


def act(state: AgentState) -> dict[str, Any]:
    # TODO: queue the approved message to the ops console outbox, or add the instruction to the batch file.
    return _step(state, "act", action="queued_outbound_message")


def log(state: AgentState) -> dict[str, Any]:
    status = state.get("status", "done")
    final = "done" if status in {"approved", "running"} else status
    return {"status": final, **_step(state, "log", final_status=final)}
