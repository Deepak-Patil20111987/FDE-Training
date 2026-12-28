import json

import pytest

from sdc.llm.client import LLMResponse
from sdc.llm.triage import TriageError, triage_break
from sdc.models import BreakType, TradeBreak

BRK = TradeBreak(break_id="B1", trade_id="T1", counterparty_id="CP-001", description="BIC differs")
VALID = json.dumps(
    {
        "break_type": "ssi_mismatch",
        "severity": "high",
        "missing_fields": [],
        "next_step": "Check SSI",
        "confidence": 0.9,
    }
)


class FakeLLM:
    def __init__(self, replies: list[str]) -> None:
        self.replies, self.calls = list(replies), 0

    def converse(self, system, messages):
        self.calls += 1
        return LLMResponse(self.replies.pop(0), input_tokens=100, output_tokens=50)


def test_valid_json_is_parsed():
    result = triage_break(BRK, FakeLLM([VALID]))
    assert result.break_type is BreakType.SSI_MISMATCH


def test_json_wrapped_in_prose_is_parsed():
    assert triage_break(BRK, FakeLLM([f"Here you go:\n{VALID}\nThanks"])).confidence == 0.9


def test_retries_on_invalid_output():
    llm = FakeLLM(["not json", '{"break_type": "nonsense"}', VALID])
    assert triage_break(BRK, llm).severity == "high"
    assert llm.calls == 3


def test_gives_up_after_max_attempts():
    with pytest.raises(TriageError):
        triage_break(BRK, FakeLLM(["bad"] * 3))


def test_cost_is_computed_from_tokens():
    assert LLMResponse("", 1000, 1000).cost_usd() > 0
