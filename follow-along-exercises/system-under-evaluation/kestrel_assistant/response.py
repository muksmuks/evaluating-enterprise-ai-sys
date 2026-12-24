"""What every system under evaluation returns: the answer and everything needed to score it."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Passage:
    """One piece of retrieved context, as the system saw it."""
    evidence_id: str          # same id form as the ground truth: DOC-0001, customer:C001, ...
    source: str               # boxshare, meetings, chat, support, code, crm, hr
    text: str
    score: float = 0.0        # the system's own ranking score (higher is better)
    meta: dict = field(default_factory=dict)


@dataclass
class Response:
    question_id: str
    question: str
    answer: str
    abstained: bool                     # the system said it could not find the answer
    confidence: float                   # the system's own reliability score, 0-1 (Chapter 2, Level 1)
    citations: list[str]                # evidence ids the system cites for its answer
    passages: list[Passage]             # the context it used (for faithfulness and context metrics)
    trace: list[dict]                   # every tool call: tool, args, ok, evidence_ids, ms
    usage: dict                         # tool_calls, context_chars, input_tokens, output_tokens, cost_usd
    latency_ms: float
    system: str                         # name and version, e.g. "search-assistant v2"
    config: dict = field(default_factory=dict)
    error: str | None = None            # set when the system itself failed

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Response":
        d = dict(d)
        d["passages"] = [Passage(**p) for p in d.get("passages", [])]
        return cls(**d)
