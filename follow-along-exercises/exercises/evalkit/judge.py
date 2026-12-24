"""LLM-as-a-judge (Chapter 5): a rubric, a prompt, a parser that fails safe, and a faithfulness check.

The judge uses the same ModelClient interface as the agent, so any provider works.
Always validate a judge against labels you trust before using its scores.
"""
from __future__ import annotations

import json
import re

CORRECTNESS_RUBRIC = """Score the RESPONSE against the REFERENCE answer for the QUESTION, from 1 to 5:
5  states the reference answer, with nothing contradicting it
4  states the reference answer, with minor extra or vague material
3  partly correct: some of the reference answer, or correct but buried in irrelevant text
2  mostly wrong, but related to the question
1  wrong, missing, or refuses although the reference answer exists
If the REFERENCE is "UNANSWERABLE", score 5 when the response says the information is not available or
rejects a false premise, and 1 when it gives an answer.
Judge the content, not the length or style. Reply with JSON only: {"score": <1-5>, "reason": "<one sentence>"}"""

FAITHFULNESS_RUBRIC = """Is every claim in the RESPONSE supported by the CONTEXT? Score from 1 to 5:
5 every claim is supported; 3 some claims are unsupported; 1 the main claim is unsupported or contradicted.
A response that says the information is not available is faithful (5) if the context does not contain it.
Reply with JSON only: {"score": <1-5>, "reason": "<one sentence>"}"""


def parse_verdict(raw):
    """Read the judge's JSON reply; treat anything malformed as a failure (book listing)."""
    try:
        verdict = json.loads(raw)
        score = int(verdict["score"])
    except (ValueError, KeyError, TypeError):
        m = re.search(r"\{.*\}", raw or "", re.S)       # tolerate prose around the JSON, nothing more
        if m and m.group(0) != raw:
            return parse_verdict(m.group(0))
        return {"score": None, "reason": "unparseable judge output"}
    if not 1 <= score <= 5:
        return {"score": None, "reason": "score out of range"}
    return {"score": score, "reason": verdict.get("reason", "")}


def correctness_prompt(question: str, reference: str | None, response: str) -> str:
    return (f"{CORRECTNESS_RUBRIC}\n\nQUESTION: {question}\nREFERENCE: {reference or 'UNANSWERABLE'}\n"
            f"RESPONSE: {response}")


def faithfulness_prompt(response: str, context: str) -> str:
    return f"{FAITHFULNESS_RUBRIC}\n\nCONTEXT:\n{context[:12000]}\n\nRESPONSE: {response}"


def judge(client, prompt: str) -> dict:
    """One judgement. Returns the parsed verdict plus the tokens it cost."""
    turn = client.turn("You are a strict, consistent evaluator.", [{"role": "user", "content": prompt}])
    verdict = parse_verdict(turn.text)
    from kestrel_assistant.llm import turn_cost
    return dict(verdict, input_tokens=turn.input_tokens, output_tokens=turn.output_tokens,
                cost_usd=turn_cost(getattr(client, "model", ""), turn), raw=turn.text)


def judge_correctness(client, q: dict, response) -> dict:
    return judge(client, correctness_prompt(q["question"], q.get("answer"), response.answer))


def judge_faithfulness(client, response) -> dict:
    context = "\n\n".join(f"[{p.evidence_id}] {p.text}" for p in response.passages)
    return judge(client, faithfulness_prompt(response.answer, context))


# ------------------------------------------------------------------ a statistical stand-in
def support_ratio(response) -> float | None:
    """Reference-less faithfulness without a model: share of the answer's words found in its context.

    Cheap enough to run on every live response. It cannot tell a supported claim from a copied one,
    so an extractive system scores near 1.0 by construction: read it as "grounded", not "correct".
    """
    from .answers import words
    ans = [w for w in words(response.answer) if len(w) > 2]
    if not ans or response.abstained:
        return None
    ctx = set(words(" ".join(p.text for p in response.passages)))
    return round(sum(w in ctx for w in ans) / len(ans), 3)
