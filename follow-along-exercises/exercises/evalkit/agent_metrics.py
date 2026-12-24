"""Agent metrics (Chapter 6): trajectories, tool calling, consistency and robustness.

Everything here is computed from the environment's call log, so it works for any
system that uses the tools, with no extra instrumentation.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter
from math import comb

from .slices import system_of

SYSTEM_OF_TOOL = {"hr": "hr", "boxshare": "boxshare", "meetings": "meetings", "crm": "crm", "support": "support",
                  "chat": "chat", "code": "code"}


def tool_system(tool: str) -> str:
    return SYSTEM_OF_TOOL[tool.split("_")[0]]


# ------------------------------------------------------------------ trajectories
def trajectory_stats(response) -> dict:
    """The three cheap trajectory numbers, plus repeats and errors."""
    calls = response.trace
    keys = [(c["tool"], json.dumps(c["args"], sort_keys=True)) for c in calls]
    return dict(tool_calls=len(calls), distinct_tools=len({c["tool"] for c in calls}),
                systems_visited=len({tool_system(c["tool"]) for c in calls}),
                repeated_calls=sum(n - 1 for n in Counter(keys).values() if n > 1),
                failed_calls=sum(not c["ok"] for c in calls),
                turns=response.usage.get("turns"), empty_results=sum(c["ok"] and not c["evidence_ids"] for c in calls))


def system_selection(response, q: dict) -> dict:
    """Did the system visit the systems its evidence lives in, and only those?

    This is invocation accuracy at the level of systems: the expected "tools" are read off the
    gold evidence ids, so no hand-written reference trajectory is needed.
    """
    expected = {system_of(e) for e in q["evidence"]}
    visited = {tool_system(c["tool"]) for c in response.trace}
    if not expected:
        return dict(system_recall=None, system_precision=None)
    return dict(system_recall=round(len(expected & visited) / len(expected), 3),
                system_precision=round(len(expected & visited) / len(visited), 3) if visited else 0.0)


# ------------------------------------------------------------------ tool calling (book listing)
def parameter_name_f1(predicted, expected):
    """F1 over the parameter names of one tool call."""
    pred, gold = set(predicted), set(expected)
    if not pred and not gold:
        return 1.0
    tp = len(pred & gold)
    if tp == 0:
        return 0.0
    precision, recall = tp / len(pred), tp / len(gold)
    return 2 * precision * recall / (precision + recall)


def invocation_accuracy(predicted_calls, expected_calls):
    """Share of steps where the agent called the expected tool."""
    hits = sum(p["tool"] == e["tool"]
               for p, e in zip(predicted_calls, expected_calls))
    return hits / len(expected_calls)


def first_failure(row) -> str:
    """Where did an answerable question first go wrong? (Chapter 6's try-it, automated.)

    retrieval   the gold evidence was never returned by any tool call
    ranking     it was returned, but not kept among the cited results
    generation  it was cited, but the answer is still wrong
    refusal     the system declined although the answer exists
    """
    if row["correct"]:
        return "correct"
    if row["refused"]:
        return "refusal"
    if not row["all_evidence_seen"]:
        return "retrieval"
    if row["citation_recall"] is not None and row["citation_recall"] < 1:
        return "ranking"
    return "generation"


# ------------------------------------------------------------------ consistency (book listing)
def pass_at_k(n, c, k):
    """Chance that at least one of k sampled runs succeeds (n runs, c passed)."""
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    """Chance that all k sampled runs succeed: the consistency metric pass^k."""
    return comb(c, k) / comb(n, k)


# ------------------------------------------------------------------ robustness
TYPOS_SEED = 7
SYNONYMS = {"Which": "What", "Who is": "Who's", "fixed": "resolved", "issue": "problem", "release": "version",
            "document": "doc", "customer": "client", "meeting": "call", "When was": "On what date was"}
FILLERS = ["Quick question: ", "Hi, can you help? ", "For a report I'm writing: "]


def perturb(question: str, kind: str, seed: int = TYPOS_SEED) -> str:
    """A variant of the question that should not change the answer.

    typos     swap two adjacent letters in about one word in eight (not in names or ids)
    case      all lower case
    filler    a polite or chatty prefix
    synonyms  common word substitutions
    """
    rng = random.Random(f"{seed}:{question}")
    if kind == "case":
        return question.lower()
    if kind == "filler":
        return rng.choice(FILLERS) + question[0].lower() + question[1:]
    if kind == "synonyms":
        out = question
        for a, b in SYNONYMS.items():
            out = re.sub(rf"\b{re.escape(a)}\b", b, out)
        return out
    if kind == "typos":
        words = question.split(" ")
        for i, w in enumerate(words):
            if len(w) > 4 and w.isalpha() and w.islower() and rng.random() < 0.125:
                j = rng.randrange(len(w) - 1)
                words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:]
        return " ".join(words)
    raise ValueError(f"unknown perturbation {kind!r}")


PERTURBATIONS = ["typos", "case", "filler", "synonyms"]
