"""Retrieval metrics (Chapter 5) and evidence scoring from the call log (Chapter 6).

Two places to look for evidence, and they answer different questions:

    retrieved   every evidence id any tool call returned (from the call log):
                did the system *see* the right records? -> context recall
    cited       the evidence ids the system gives with its answer:
                did it *use* the right records?          -> citation recall and precision
"""
from __future__ import annotations

import math

# A call to one of these tools reads a whole table, which is the evidence for computed answers.
TABLE_TOOLS = {"hr_sql": "employees.csv", "crm_list_customers": "customers.csv", "crm_list_deals": "deals.csv"}


# ------------------------------------------------------------------ the classic metrics (book listing)
def precision_at_k(retrieved, relevant, k):
    """Share of the top-k retrieved ids that are relevant."""
    top_k = retrieved[:k]
    return sum(doc in relevant for doc in top_k) / k


def recall_at_k(retrieved, relevant, k):
    """Share of all relevant ids that appear in the top k."""
    if not relevant:
        return 1.0
    return len(set(retrieved[:k]) & set(relevant)) / len(relevant)


def reciprocal_rank(retrieved, relevant):
    """1 / rank of the first relevant id (0 if none): rewards putting a right answer first."""
    for i, doc in enumerate(retrieved, 1):
        if doc in relevant:
            return 1 / i
    return 0.0


def ndcg_at_k(retrieved, relevant, k):
    """Discounted gain of relevant ids by rank, divided by the best possible ordering."""
    dcg = sum(1 / math.log2(i + 2) for i, doc in enumerate(retrieved[:k]) if doc in relevant)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), k)))
    return dcg / ideal if ideal else 1.0


# ------------------------------------------------------------------ evidence from a response
def retrieved_ids(response) -> list[str]:
    """Evidence ids in the order the system first saw them, plus tables read whole."""
    out = []
    for call in response.trace:
        out += call.get("evidence_ids", [])
        if call.get("ok") and call["tool"] in TABLE_TOOLS and reads_whole_table(call):
            out.append(TABLE_TOOLS[call["tool"]])
    return list(dict.fromkeys(out))


def reads_whole_table(call: dict) -> bool:
    """A list call, or SQL that aggregates or has no WHERE clause, reads the table rather than one record."""
    if call["tool"] != "hr_sql":
        return True
    sql = call["args"].get("sql", "").lower()
    return "where" not in sql or any(f in sql for f in ("count(", "sum(", "avg(", "group by"))


def score_retrieval(response, q: dict, k: int = 5) -> dict:
    """Retrieval metrics for one answerable question. Unanswerable questions have no gold evidence."""
    gold = set(q["evidence"])
    if not gold:
        return dict(context_recall=None, citation_recall=None, citation_precision=None, mrr=None,
                    recall_at_k=None, all_evidence_seen=None)
    seen = retrieved_ids(response)
    cited = response.citations
    return dict(
        context_recall=round(recall_at_k(seen, gold, len(seen) or 1), 3),
        citation_recall=round(recall_at_k(cited, gold, len(cited) or 1), 3),
        citation_precision=round(len(set(cited) & gold) / len(cited), 3) if cited else None,
        mrr=round(reciprocal_rank(cited, gold), 3),
        recall_at_k=round(recall_at_k(cited, gold, k), 3),
        all_evidence_seen=gold <= set(seen),
    )
