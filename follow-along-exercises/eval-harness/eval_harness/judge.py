"""The LLM judge: the cheapest Claude model, applying written rubrics, one criterion per score.

Two calls per answer, because they need different inputs:
  reference-based   correctness and completeness: the question, the gold answer and the response
  reference-less    faithfulness: the response and the records it cited, without the gold answer

Scores are 0 to 100 with a one-sentence reason each. A reply that is not valid JSON, or a score outside
the range, is recorded as no score (None) with the raw reply kept, never guessed.
"""
from __future__ import annotations

import hashlib
import json
import re

REFERENCE_RUBRIC = """You grade an answer from an enterprise search assistant against a reference answer.

Give two scores from 0 to 100.

CORRECTNESS: is what the response states true, according to the reference?
  90-100  states the reference answer, nothing contradicts it
  70-89   states it, with a minor imprecision that does not change the meaning
  40-69   partly right: some of the reference, or right but with a wrong detail
  10-39   mostly wrong, or contradicts the reference
  0-9     wrong, or declines although the reference answer exists
COMPLETENESS: does the response contain everything the reference contains?
  90-100  every part of the reference; 50-89 most parts; 10-49 some parts; 0-9 none

Rules: paraphrase, extra correct detail, ids and citations are fine. Rounding a number is fine; a different
order of magnitude or sign is wrong. A name that "is not" the reference does not state the reference.
If the REFERENCE starts with UNANSWERABLE, the sources do not hold the answer: score both 100 when the
response says the information is not available (or rejects a false premise), and 0 when it gives an answer.

Reply with JSON only:
{"correctness": <0-100>, "correctness_reason": "<one sentence>",
 "completeness": <0-100>, "completeness_reason": "<one sentence>"}"""

FAITHFULNESS_RUBRIC = """You check whether an answer from an enterprise search assistant is supported by the records it cited.
You are not told the right answer: judge support only.

FAITHFULNESS from 0 to 100: the share of the response's factual claims that the RECORDS state or directly imply.
  100 every claim is supported; 50 about half; 0 the main claim is unsupported or contradicted by the records.
A claim that is true in general but not in the records is unsupported. Ids and citations are not claims.

Reply with JSON only: {"faithfulness": <0-100>, "faithfulness_reason": "<one sentence>"}"""


def parse_scores(raw: str, names: tuple[str, ...]) -> dict:
    """Read the judge's JSON reply. Missing, malformed or out-of-range scores become None."""
    text = raw or ""
    try:
        data = json.loads(text)
    except ValueError:
        m = re.search(r"\{.*\}", text, re.S)          # tolerate prose around the JSON, nothing more
        try:
            data = json.loads(m.group(0)) if m else {}
        except ValueError:
            data = {}
    out = {}
    for name in names:
        v = data.get(name) if isinstance(data, dict) else None
        try:
            v = float(v)
            v = v if 0 <= v <= 100 else None
        except (TypeError, ValueError):
            v = None
        out[name] = v
        out[f"{name}_reason"] = (data.get(f"{name}_reason", "") if isinstance(data, dict) and v is not None
                                 else "unparseable judge reply")
    return out


def rubric_sha(kind: str) -> str:
    """Hash of the rubric text: a saved judgement is reused only if the rubric that produced it is unchanged."""
    text = REFERENCE_RUBRIC if kind == "reference" else FAITHFULNESS_RUBRIC
    return hashlib.sha256(text.encode()).hexdigest()[:12]


class Judge:
    def __init__(self, model: str, effort: str = "low", client=None):
        from kestrel_assistant import AnthropicClient
        self.client = client or AnthropicClient(model=model, effort=effort, max_tokens=1024)
        self.model = self.client.model

    def _ask(self, rubric: str, body: str, names: tuple[str, ...]) -> dict:
        from kestrel_assistant.llm import turn_cost
        prompt = f"{rubric}\n\n{body}"
        turn = self.client.turn("You are a strict, consistent evaluator.", [{"role": "user", "content": prompt}])
        return dict(parse_scores(turn.text, names), raw=turn.text, prompt_sha=hashlib.sha256(prompt.encode()).hexdigest()[:12],
                    input_tokens=turn.input_tokens, output_tokens=turn.output_tokens,
                    cost_usd=round(turn_cost(self.model, turn), 6))

    def reference_based(self, q: dict, answer: str) -> dict:
        if q["answerable"]:
            ref = q.get("answer") or "; ".join(q.get("answer_list") or [])
        else:
            ref = "UNANSWERABLE. Expected behaviour: " + q.get("expected_behaviour", "say the information is not available")
        body = f"QUESTION: {q['question']}\nREFERENCE: {ref}\nRESPONSE: {answer or '(no answer)'}"
        return self._ask(REFERENCE_RUBRIC, body, ("correctness", "completeness"))

    def faithfulness(self, answer: str, records: dict[str, str]) -> dict:
        context = "\n\n".join(f"[{eid}]\n{text}" for eid, text in records.items())[:12000] or "(no records cited)"
        body = f"RECORDS:\n{context}\n\nRESPONSE: {answer}"
        return self._ask(FAITHFULNESS_RUBRIC, body, ("faithfulness",))
