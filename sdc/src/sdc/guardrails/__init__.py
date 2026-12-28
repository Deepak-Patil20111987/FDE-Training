"""Local guardrails. Bedrock Guardrails config is added in Sprint 3 (increment 3.7)."""

from sdc.guardrails.redact import RedactingFilter, redact

__all__ = ["RedactingFilter", "redact"]
