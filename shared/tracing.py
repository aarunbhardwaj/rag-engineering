"""Lightweight tracing helpers for RAG pipelines (used in NB26+)."""

from __future__ import annotations

import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Dict, Iterator, List


@dataclass
class Span:
    name: str
    start_ms: float
    end_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration_ms(self) -> float:
        return self.end_ms - self.start_ms


class Trace:
    def __init__(self, trace_id: str | None = None):
        self.trace_id = trace_id or str(uuid.uuid4())[:12]
        self.spans: List[Span] = []

    @contextmanager
    def span(self, name: str, **metadata: Any) -> Iterator[None]:
        t0 = time.perf_counter() * 1000
        try:
            yield
        finally:
            t1 = time.perf_counter() * 1000
            self.spans.append(Span(name, t0, t1, dict(metadata)))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "spans": [
                {
                    "name": s.name,
                    "duration_ms": round(s.duration_ms, 2),
                    **s.metadata,
                }
                for s in self.spans
            ],
            "total_ms": round(sum(s.duration_ms for s in self.spans), 2),
        }
