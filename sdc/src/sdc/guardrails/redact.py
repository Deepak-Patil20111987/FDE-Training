"""Mask account numbers before text reaches logs or traces (increment 3.7 seed)."""

import logging
import re

# IBAN-like strings, then any long run of digits (8 or more), possibly with spaces or dashes.
_PATTERNS = [
    re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b"),
    re.compile(r"\b\d(?:[ -]?\d){7,}\b"),
]


def redact(text: str) -> str:
    for pattern in _PATTERNS:
        text = pattern.sub(lambda m: "****" + re.sub(r"\D", "", m.group())[-4:], text)
    return text


class RedactingFilter(logging.Filter):
    """Attach to log handlers so account numbers never appear in clear text."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact(record.getMessage())
        record.args = None
        return True
