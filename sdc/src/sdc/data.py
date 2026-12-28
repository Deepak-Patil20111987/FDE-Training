"""Loaders for the synthetic data pack in ``data/``. All data is invented."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from sdc.config import get_settings
from sdc.models import TradeBreak


def _load(name: str, data_dir: Path | None = None) -> Any:
    path = (data_dir or get_settings().data_dir) / name
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache
def load_breaks() -> dict[str, TradeBreak]:
    return {b["break_id"]: TradeBreak(**b) for b in _load("sample_breaks.json")}


@lru_cache
def load_trades() -> dict[str, dict[str, Any]]:
    return {t["trade_id"]: t for t in _load("trades.json")}


@lru_cache
def load_ssi() -> dict[str, dict[str, Any]]:
    return {s["counterparty_id"]: s for s in _load("ssi.json")}
