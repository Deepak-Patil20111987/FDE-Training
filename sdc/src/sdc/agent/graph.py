"""LangGraph agent v1 (increment 2.6).

intake -> classify -> extract -> retrieve_sop -> lookup -> propose
       -> approve (human interrupt) -> act -> log
       -> escalate (low confidence) -> log
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Any

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from sdc.agent.nodes import steps
from sdc.agent.state import AgentState
from sdc.config import get_settings
from sdc.data import load_breaks
from sdc.models import BreakType, TradeBreak
from sdc.rag.retriever import LocalSopRetriever


def rule_based_triage(brk: TradeBreak) -> dict[str, Any]:
    """Offline stand-in for the Bedrock triage call. Swap for sdc.llm.triage.triage_break."""
    if brk.break_type_hint:
        return {
            "break_type": brk.break_type_hint.value,
            "severity": "medium",
            "missing_fields": [],
            "next_step": "Verify the reference record and contact the counterparty.",
            "confidence": 0.8,
        }
    return {
        "break_type": BreakType.UNMATCHED_CONFIRMATION.value,
        "severity": "medium",
        "missing_fields": [],
        "next_step": "Review manually.",
        "confidence": 0.3,
    }


def _local_tools() -> dict[str, Callable[..., dict[str, Any]]]:
    # TODO(2.7): replace with an MCP client session to sdc.mcp_servers.* (no direct imports).
    from sdc.mcp_servers.ssi_lookup.server import get_ssi
    from sdc.mcp_servers.trade_lookup.server import get_trade

    return {"get_trade": get_trade, "get_ssi": get_ssi}


@dataclass
class AgentDeps:
    load_break: Callable[[str], TradeBreak] = field(default=lambda bid: load_breaks()[bid])
    triage: Callable[[TradeBreak], dict[str, Any]] = rule_based_triage
    retrieve: Callable[[str], list[dict[str, Any]]] | None = None
    tools: dict[str, Callable[..., dict[str, Any]]] = field(default_factory=_local_tools)

    def __post_init__(self) -> None:
        if self.retrieve is None:
            retriever = LocalSopRetriever()
            self.retrieve = lambda q: [c.model_dump() for c in retriever.retrieve(q)]


def build_graph(deps: AgentDeps | None = None, checkpointer: BaseCheckpointSaver | None = None):
    deps = deps or AgentDeps()
    settings = get_settings()
    g = StateGraph(AgentState)
    g.add_node("intake", partial(steps.intake, load_break=deps.load_break))
    g.add_node("classify", partial(steps.classify, triage=deps.triage))
    g.add_node("extract", steps.extract)
    g.add_node("retrieve_sop", partial(steps.retrieve_sop, retrieve=deps.retrieve))
    g.add_node("lookup", partial(steps.lookup, tools=deps.tools))
    g.add_node("propose", steps.propose)
    g.add_node("escalate", steps.escalate)
    g.add_node("approve", steps.approve)
    g.add_node("act", steps.act)
    g.add_node("log", steps.log)

    g.add_edge(START, "intake")
    g.add_edge("intake", "classify")
    g.add_conditional_edges(
        "classify",
        lambda s: (
            "escalate" if s["triage"]["confidence"] < settings.escalation_confidence_threshold else "extract"
        ),
    )
    g.add_edge("extract", "retrieve_sop")
    g.add_edge("retrieve_sop", "lookup")
    g.add_edge("lookup", "propose")
    g.add_edge("propose", "approve")
    g.add_conditional_edges("approve", lambda s: "act" if s["status"] == "approved" else "log")
    g.add_edge("act", "log")
    g.add_edge("escalate", "log")
    g.add_edge("log", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


def run_config(thread_id: str) -> dict[str, Any]:
    """Graph config with a step budget: LangGraph stops the run if it exceeds the recursion limit."""
    return {"configurable": {"thread_id": thread_id}, "recursion_limit": get_settings().agent_step_budget}
