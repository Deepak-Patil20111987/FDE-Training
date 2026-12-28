from langgraph.types import Command

from sdc.agent import build_graph
from sdc.agent.graph import run_config

DECISION = {"reviewer": "analyst-2", "edited_message": None, "comment": None}


def _start(graph, thread: str, break_id: str = "BRK-0001"):
    return graph.invoke({"break_id": break_id, "steps": 0, "audit": []}, run_config(thread))


def test_graph_pauses_for_approval_before_acting():
    graph = build_graph()
    _start(graph, "t1")
    snapshot = graph.get_state(run_config("t1"))
    assert snapshot.next == ("approve",)
    assert "act" not in [a["node"] for a in snapshot.values["audit"]]


def test_approve_path_acts_and_logs():
    graph = build_graph()
    _start(graph, "t2")
    final = graph.invoke(Command(resume={"decision": "approve", **DECISION}), run_config("t2"))
    assert final["status"] == "done"
    assert [a["node"] for a in final["audit"]][-2:] == ["act", "log"]
    assert final["citations"], "SSI break should cite an SOP"


def test_edit_path_uses_edited_message():
    graph = build_graph()
    _start(graph, "t3")
    edited = {"decision": "edit", **DECISION, "edited_message": "Edited text"}
    final = graph.invoke(Command(resume=edited), run_config("t3"))
    assert final["draft_message"] == "Edited text"


def test_reject_path_does_not_act():
    graph = build_graph()
    _start(graph, "t4")
    final = graph.invoke(Command(resume={"decision": "reject", **DECISION}), run_config("t4"))
    assert final["status"] == "rejected"
    assert "act" not in [a["node"] for a in final["audit"]]


def test_low_confidence_break_is_escalated():
    final = _start(build_graph(), "t5", break_id="BRK-0006")
    assert final["status"] == "escalated"
    assert final["steps"] <= 5


def test_ssi_lookup_masks_account_numbers():
    graph = build_graph()
    state = _start(graph, "t6")
    assert state["lookups"]["ssi"]["account"] == "****3344"
