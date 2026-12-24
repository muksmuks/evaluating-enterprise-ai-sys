"""Kestrel Agent: a language model in a reason-act loop over the environment's 23 tools.

This is the agentic system the book's later chapters evaluate. It plans its own
searches, writes its own SQL, follows references from one system to another, and
finishes by calling `submit_answer` with its answer and the evidence ids it relied on.

It needs a model (see llm.py). Without credentials, use the search assistant instead.
"""
from __future__ import annotations

import json
import time

from .llm import AnthropicClient, turn_cost
from .response import Passage, Response

SUBMIT = {
    "name": "submit_answer",
    "description": "Finish: give the final answer and the evidence ids that support it. Call this exactly once, "
                   "at the end.",
    "parameters": {"type": "object", "additionalProperties": False, "required": ["answer", "evidence_ids", "found"],
                   "properties": {
                       "answer": {"type": "string", "description": "A short, direct answer."},
                       "evidence_ids": {"type": "array", "items": {"type": "string"},
                                        "description": "Evidence ids from tool results, e.g. DOC-0042, employee:E019"},
                       "found": {"type": "boolean", "description": "False if the sources do not contain the answer "
                                                                    "or the question rests on a false premise."}}},
}

SYSTEM = """You are Kestrelmark's internal search assistant. Today is {today}.
Answer the employee's question using only the company systems available through your tools:
HR (SQL), Boxshare documents and meeting transcripts (semantic search), and the CRM, Support, Chat and Code APIs.

- Search before answering. Follow references: a chat thread may name a ticket, a ticket a customer, a pull
  request an author.
- For counts, totals and rankings, compute the answer from the records rather than estimating it.
- Prefer current documents over superseded ones.
- If the sources do not contain the answer, or the question assumes something the sources contradict, say so
  plainly and set found to false. Never guess.
- Finish by calling submit_answer once, with a short answer and the evidence ids of the records you used."""


class ToolAgent:
    def __init__(self, env, client=None, max_turns: int = 12, max_result_chars: int = 12000, version: str = "a1"):
        self.env = env
        self.client = client or AnthropicClient()
        self.max_turns = max_turns
        self.max_result_chars = max_result_chars
        self.name = f"tool-agent {version} ({self.client.model})"
        self.tools = env.tool_specs() + [SUBMIT]

    def answer(self, question: dict | str, run_id: str | None = None) -> Response:
        q = question["question"] if isinstance(question, dict) else question
        qid = question.get("id", "") if isinstance(question, dict) else ""
        run_id = run_id or qid
        started = time.time()
        system = SYSTEM.format(today=self.env.today)
        messages: list[dict] = [{"role": "user", "content": q}]
        tokens_in = tokens_out = 0
        spent = 0.0
        final, error, turns = None, None, 0
        seen_text: dict[str, str] = {}       # evidence id -> the record as the agent saw it
        try:
            for turns in range(1, self.max_turns + 1):
                turn = self.client.turn(system, messages, self.tools)
                tokens_in += turn.input_tokens
                spent += turn_cost(self.client.model, turn)
                tokens_out += turn.output_tokens
                if turn.stop_reason == "refusal":
                    error = "the model declined the request"
                    break
                messages.append(self.client.assistant_message(turn))
                if not turn.tool_calls:
                    final = {"answer": turn.text.strip(), "evidence_ids": [], "found": True}
                    break
                results = []
                for call in turn.tool_calls:
                    if call.name == "submit_answer":
                        final = call.args
                        results.append((call, "submitted", False))
                        continue
                    out = self.env.call(call.name, run_id=run_id, **call.args)
                    remember_records(out, seen_text)
                    text = json.dumps(out, ensure_ascii=False)
                    if len(text) > self.max_result_chars:
                        text = text[: self.max_result_chars] + ' ... [truncated: narrow the query or page]'
                    results.append((call, text, "error" in out))
                if final is not None:
                    break
                messages.append(self.client.tool_results_message(results))
        except Exception as e:          # a failed run is a result too: record it, do not crash the benchmark
            error = f"{type(e).__name__}: {e}"
        trace = self.env.calls(run_id)
        final = final or {"answer": "", "evidence_ids": [], "found": False}
        abstained = not final.get("found", True) or not final.get("answer")
        seen = {e for c in trace for e in c["evidence_ids"]}
        citations = [e for e in final.get("evidence_ids", []) if isinstance(e, str)]
        return Response(
            question_id=qid, question=q, answer=final.get("answer", ""), abstained=abstained,
            confidence=0.0 if abstained else 1.0, citations=citations,
            passages=[Passage(e, "cited", seen_text.get(e, "")) for e in citations if e in seen],
            trace=trace,
            usage=dict(tool_calls=len(trace), turns=turns, context_chars=0, input_tokens=tokens_in,
                       output_tokens=tokens_out, cost_usd=round(spent, 6)),
            latency_ms=round((time.time() - started) * 1000, 1), system=self.name,
            config=dict(model=self.client.model, effort=getattr(self.client, "effort", None),
                        max_turns=self.max_turns), error=error)


def remember_records(result, store: dict, limit: int = 4000) -> None:
    """Keep the text of every record a tool returned, so cited evidence can be checked for faithfulness."""
    if isinstance(result, dict):
        if isinstance(result.get("evidence_id"), str):
            store.setdefault(result["evidence_id"], json.dumps(result, ensure_ascii=False)[:limit])
        for v in result.values():
            remember_records(v, store, limit)
    elif isinstance(result, list):
        for v in result:
            remember_records(v, store, limit)
    if isinstance(result, dict) and "rows" in result and "columns" in result:   # HR SQL results
        cols = result["columns"]
        if "employee_id" in cols:
            i = cols.index("employee_id")
            for row in result["rows"]:
                store.setdefault(f"employee:{row[i]}", json.dumps(dict(zip(cols, row)), ensure_ascii=False))
