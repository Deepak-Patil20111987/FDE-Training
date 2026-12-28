"""Domain models shared across the backend."""

from enum import StrEnum

from pydantic import BaseModel, Field


class BreakType(StrEnum):
    SSI_MISMATCH = "ssi_mismatch"
    ALLOCATION = "missing_or_wrong_allocation"
    PRICE_QUANTITY = "price_or_quantity_mismatch"
    UNMATCHED_CONFIRMATION = "unmatched_confirmation"
    CORPORATE_ACTION = "corporate_action_impact"
    INSUFFICIENT_SECURITIES = "insufficient_securities"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TradeBreak(BaseModel):
    break_id: str
    trade_id: str
    counterparty_id: str
    description: str
    source: str = "break_file"  # break_file | email | ops_console
    break_type_hint: BreakType | None = None


class TriageResult(BaseModel):
    """Structured output of the triage call (increment 2.1)."""

    break_type: BreakType
    severity: Severity
    missing_fields: list[str] = Field(default_factory=list)
    next_step: str
    confidence: float = Field(ge=0.0, le=1.0)


class Citation(BaseModel):
    document: str
    section: str
    snippet: str = ""


class ApprovalDecision(BaseModel):
    decision: str = Field(pattern="^(approve|edit|reject)$")
    reviewer: str
    edited_message: str | None = None
    comment: str | None = None
