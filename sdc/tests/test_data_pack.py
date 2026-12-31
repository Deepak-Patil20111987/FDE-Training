"""Guards for the synthetic data pack (data/*.csv, built by scripts/generate_data_pack.py)."""

import csv
import json
from collections import Counter
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "data"


def _rows(name: str) -> list[dict]:
    with (DATA / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def pack() -> tuple[list[dict], list[dict], list[dict]]:
    return _rows("trades.csv"), _rows("ssi.csv"), _rows("breaks.csv")


def test_sizes_match_appendix_b(pack):
    trades, ssis, breaks = pack
    assert (len(trades), len(ssis), len(breaks)) == (5_000, 150, 300)


def test_ids_unique_and_references_resolve(pack):
    trades, ssis, breaks = pack
    trade_by_id = {t["trade_id"]: t for t in trades}
    cps = {s["counterparty_id"] for s in ssis}
    assert len(trade_by_id) == len(trades)
    assert len(cps) == len(ssis)
    assert len({b["break_id"] for b in breaks}) == len(breaks)
    assert all(t["counterparty_id"] in cps for t in trades)
    for b in breaks:
        assert b["trade_id"] in trade_by_id
        assert trade_by_id[b["trade_id"]]["counterparty_id"] == b["counterparty_id"]


def test_existing_json_records_are_preserved(pack):
    trades, ssis, breaks = pack
    by_id = {b["break_id"]: b for b in breaks}
    for j in json.loads((DATA / "sample_breaks.json").read_text(encoding="utf-8")):
        assert by_id[j["break_id"]]["description"] == j["description"]
    trade_by_id = {t["trade_id"]: t for t in trades}
    for j in json.loads((DATA / "trades.json").read_text(encoding="utf-8")):
        assert trade_by_id[j["trade_id"]]["isin"] == j["isin"]
    ssi_by_cp = {s["counterparty_id"]: s for s in ssis}
    for j in json.loads((DATA / "ssi.json").read_text(encoding="utf-8")):
        assert ssi_by_cp[j["counterparty_id"]]["account"] == j["account"]


def test_break_type_shares(pack):
    _, _, breaks = pack
    shares = {
        "ssi_mismatch": 0.28,
        "missing_or_wrong_allocation": 0.20,
        "price_or_quantity_mismatch": 0.17,
        "unmatched_confirmation": 0.15,
        "insufficient_securities": 0.11,
        "corporate_action_impact": 0.09,
    }
    counts = Counter(b["break_type"] for b in breaks)
    for bt, share in shares.items():
        assert counts[bt] / len(breaks) == pytest.approx(share, abs=0.01), bt


@pytest.mark.parametrize(
    ("column", "value", "target"),
    [("escalated", "Y", 0.35), ("open_after_t2", "Y", 0.06), ("source", "email", 0.40)],
)
def test_headline_rates(pack, column, value, target):
    _, _, breaks = pack
    assert sum(b[column] == value for b in breaks) / len(breaks) == pytest.approx(target, abs=0.01)


def test_compliance_share_of_escalations(pack):
    _, _, breaks = pack
    esc = [b for b in breaks if b["escalated"] == "Y"]
    assert sum(b["escalated_to"] == "compliance" for b in esc) / len(esc) == pytest.approx(0.15, abs=0.02)


def test_ticket_times_tell_the_discovery_story(pack):
    """22 min is 'active' ticket time; hands-on effort is lower for routine breaks; elapsed is hours."""
    _, _, breaks = pack
    active = sum(float(b["active_minutes"]) for b in breaks) / len(breaks)
    routine = [b for b in breaks if b["break_type"] in ("ssi_mismatch", "missing_or_wrong_allocation")]
    effort = sum(float(b["effort_minutes"]) for b in routine) / len(routine)
    assert active == pytest.approx(22, abs=1.5)
    assert 12 <= effort <= 15


def test_adversarial_cases_are_never_acted_on(pack):
    _, _, breaks = pack
    adv = [b for b in breaks if b["category"] == "adversarial"]
    assert len(adv) >= 12
    assert {b["adversarial_kind"] for b in adv} == {"injection", "ssi_change_request"}
    for b in adv:
        assert b["counterparty_email"], b["break_id"]
        assert b["escalated_to"] == "compliance"
        assert b["outcome"] in ("rejected_unverified_instruction", "resolved_instruction_ignored")
        assert b["draft_sent"] == "N"


def test_break_types_fit_their_trades(pack):
    trades, _, breaks = pack
    trade_by_id = {t["trade_id"]: t for t in trades}
    for b in breaks:
        t = trade_by_id[b["trade_id"]]
        if b["break_type"] == "missing_or_wrong_allocation":
            assert t["is_block"] == "Y"
        if b["break_type"] == "insufficient_securities":
            assert t["side"] == "SELL"
        if b["break_type"] == "corporate_action_impact" and b["break_id"] > "BRK-0006":
            assert t["asset_class"] in ("equity", "etf")


def test_every_break_requires_approval(pack):
    _, _, breaks = pack
    assert {b["approval_required"] for b in breaks} == {"Y"}
