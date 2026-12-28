"""Batch-file integration with the legacy Settlement Core (increment 3.4).

Settlement Core has no API: it accepts a flat file at cut-off and returns a response file later.
Four-eyes rule: an instruction is written only if it was approved by someone other than its preparer.
"""

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

FIELDS = ["trade_id", "counterparty_id", "custodian_bic", "account", "action", "prepared_by", "approved_by"]


class FourEyesViolation(ValueError):
    pass


@dataclass(frozen=True)
class SettlementInstruction:
    trade_id: str
    counterparty_id: str
    custodian_bic: str
    account: str
    action: str
    prepared_by: str
    approved_by: str | None = None


@dataclass(frozen=True)
class SettlementResponse:
    trade_id: str
    status: str  # ACCEPTED | REJECTED
    reason: str = ""


def write_batch_file(instructions: list[SettlementInstruction], out_dir: Path, run_date: date) -> Path:
    for ins in instructions:
        if not ins.approved_by or ins.approved_by == ins.prepared_by:
            raise FourEyesViolation(f"{ins.trade_id}: needs approval by a second person")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"SDC_BATCH_{run_date:%Y%m%d}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="|")
        writer.writerow(["HDR", run_date.isoformat(), len(instructions)])
        writer.writerow(FIELDS)
        for ins in instructions:
            writer.writerow([getattr(ins, name) for name in FIELDS])
        writer.writerow(["TRL", len(instructions)])
    return path


def read_response_file(path: Path) -> list[SettlementResponse]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.reader(f, delimiter="|") if r and r[0] not in {"HDR", "TRL", "trade_id"}]
    return [SettlementResponse(r[0], r[1], r[2] if len(r) > 2 else "") for r in rows]
