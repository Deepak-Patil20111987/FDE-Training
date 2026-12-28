from datetime import date

import pytest

from sdc.integrations.settlement_batch import (
    FourEyesViolation,
    SettlementInstruction,
    read_response_file,
    write_batch_file,
)

INS = SettlementInstruction(
    "T-1", "CP-001", "CITIGB2LXXX", "40011122233344", "AMEND_SSI", "analyst-1", "analyst-2"
)


def test_round_trip(tmp_path):
    path = write_batch_file([INS], tmp_path, date(2026, 12, 24))
    assert path.name == "SDC_BATCH_20261224.csv"
    response = tmp_path / "response.csv"
    response.write_text("HDR|2026-12-24|1\ntrade_id|status|reason\nT-1|ACCEPTED|\nTRL|1\n")
    assert read_response_file(response)[0].status == "ACCEPTED"


@pytest.mark.parametrize("approver", [None, "analyst-1"])
def test_four_eyes_is_enforced(tmp_path, approver):
    bad = SettlementInstruction(**{**INS.__dict__, "approved_by": approver})
    with pytest.raises(FourEyesViolation):
        write_batch_file([bad], tmp_path, date(2026, 12, 24))
    assert not list(tmp_path.iterdir())
