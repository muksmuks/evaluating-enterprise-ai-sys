"""Slices (Chapter 4): the ways to cut a benchmark so that a single average does not hide a failure.

Every question gets: its information need (category), its use-case family (EX or
OX), the systems its evidence lives in, how many sources it needs (hops), its
answer type, and whether the answer is computed over a whole table.
"""
from __future__ import annotations

import pandas as pd

SYSTEM_OF_PREFIX = [
    ("DOC-", "boxshare"), ("MTG-", "meetings"), ("CHT-", "chat"), ("ticket:", "support"),
    ("customer:", "crm"), ("deal:", "crm"), ("customers.csv", "crm"), ("deals.csv", "crm"),
    ("employee:", "hr"), ("employees.csv", "hr"),
]
SYSTEMS = ["hr", "boxshare", "meetings", "crm", "support", "chat", "code"]


def system_of(evidence_id: str) -> str:
    """Which of the seven systems holds a piece of evidence."""
    if "#" in evidence_id:
        return "code"
    for prefix, system in SYSTEM_OF_PREFIX:
        if evidence_id.startswith(prefix):
            return system
    raise ValueError(f"unknown evidence id {evidence_id}")


def family(q: dict) -> str:
    """Employee experience (finding knowledge) or operational experience (running a process)."""
    if not q["answerable"]:
        return "-"
    if q["check"] == "computed" or q["category"] == "customer":
        return "OX"
    if q["category"] == "artifact" and any(system_of(e) in ("support", "crm") for e in q["evidence"]):
        return "OX"
    return "EX"


def question_slices(q: dict) -> dict:
    systems = sorted({system_of(e) for e in q["evidence"]})
    return dict(category=q["category"], family=family(q), answerable=q["answerable"], hops=q["hops"],
                answer_type=q["answer_type"], computed=q["check"] == "computed", systems=systems,
                n_systems=len(systems), multi_source=q["hops"] > 1, freshness="freshness" in q["tags"],
                reason=q.get("unanswerable_reason", "-"), split=q["split"])


def add_slices(df: pd.DataFrame, by_id: dict) -> pd.DataFrame:
    """Join each scored row with its question's slices."""
    sl = pd.DataFrame([dict(id=i, **question_slices(by_id[i])) for i in df["id"]])
    return df.merge(sl, on="id", how="left")


def questions_frame(qs: list[dict]) -> pd.DataFrame:
    """The benchmark itself as a table, one row per question."""
    return pd.DataFrame([dict(id=q["id"], question=q["question"], **question_slices(q)) for q in qs])
