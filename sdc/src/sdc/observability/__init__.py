"""Tracing setup. Langfuse is wired in Sprint 4 (increment 4.3).

Until then ``trace_span`` is a no-op, so code can be instrumented now.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any


@contextmanager
def trace_span(name: str, **attributes: Any) -> Iterator[dict[str, Any]]:
    # TODO(Sprint 4): create a Langfuse span; pass attributes through sdc.guardrails.redact first.
    yield {"name": name, **attributes}
