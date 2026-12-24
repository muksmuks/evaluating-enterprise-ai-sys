"""Stage 3, evaluate: score every answer, with formulas where code can decide and a judge where it cannot.

Output
  3-scores/scores.csv          one row per (question, repeat): every metric below, plus the question's slices
  3-scores/judgements.jsonl    every judge call: scores, reasons, the raw reply, prompt hash, tokens and dollars
  3-scores/summary.json        the run's headline numbers, each with its 95% interval and the questions behind it
  3-scores/review_queue.csv    the answers a person should read: failures, and where formula and judge disagree

Why: scores are kept apart from answers so that a metric can be added, or the judge changed, and only this
stage rerun. The judgements file makes every judged score auditable; the review queue turns the cheapest
signal there is (two methods disagreeing) into a short reading list.
"""
from __future__ import annotations

import hashlib
import json
import math

import numpy as np
import pandas as pd

from .config import RunConfig, RunPaths
from .generate import load_responses, resolve_model
from .judge import Judge, rubric_sha
from .prepare import load_evalset

# Every metric the harness reports: how it is computed, and where the book defines it.
METRICS = {
    # answers (Chapter 5)
    "correct": ("statistical", "type-aware match for answerable questions; a refusal for unanswerable ones"),
    "exact_match": ("statistical", "the normalised answer equals the gold answer"),
    "token_f1": ("statistical", "word overlap with the gold answer"),
    "refused": ("statistical", "the system declined"),
    "hallucinated": ("statistical", "an unanswerable question was answered"),
    "correctness": ("judge", "0-100, the response states the reference answer"),
    "completeness": ("judge", "0-100, the response contains all of the reference"),
    "faithfulness": ("judge", "0-100, the response's claims are supported by the records it cited"),
    # retrieval (Chapter 5)
    "context_recall": ("statistical", "share of gold evidence returned by any connector call"),
    "citation_recall": ("statistical", "share of gold evidence the answer cites"),
    "citation_precision": ("statistical", "share of cited records that are gold evidence"),
    "grounded_citations": ("statistical", "share of cited records a connector call actually returned"),
    # the agent (Chapter 6)
    "tool_calls": ("statistical", "connector calls in the trajectory"),
    "failed_calls": ("statistical", "connector calls that returned an error"),
    "repeated_calls": ("statistical", "identical calls made more than once"),
    "system_recall": ("statistical", "share of the systems holding the evidence that the agent visited"),
    "turns": ("statistical", "model turns"),
    "first_failure": ("statistical", "where a wrong answer first went wrong: retrieval, ranking, generation, refusal"),
    # cost (Chapter 5)
    "tokens": ("statistical", "input plus output tokens"),
    "cost_usd": ("statistical", "dollars for this answer"),
    "latency_s": ("statistical", "seconds from question to answer"),
}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% interval for a proportion; well behaved at 0, 1 and small n, where the bootstrap collapses."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3))


def _first_failure(row: dict, q: dict) -> str:
    if row["error"]:
        return "system error"
    if row["correct"]:
        return "correct"
    if not q["answerable"]:
        return "hallucination"
    from evalkit.agent_metrics import first_failure
    return first_failure(row)


def score_statistical(r, q: dict) -> dict:
    from evalkit.agent_metrics import system_selection, trajectory_stats
    from evalkit.answers import score_answer
    from evalkit.retrieval import score_retrieval
    row = dict(score_answer(r, q))
    row.update(score_retrieval(r, q))
    t = trajectory_stats(r)
    seen = {e for c in r.trace for e in c.get("evidence_ids", [])}
    row.update(tool_calls=t["tool_calls"], failed_calls=t["failed_calls"], repeated_calls=t["repeated_calls"],
               systems_visited=t["systems_visited"], turns=t["turns"],
               system_recall=system_selection(r, q)["system_recall"],
               grounded_citations=round(np.mean([c in seen for c in r.citations]), 3) if r.citations else None,
               tokens=r.usage.get("input_tokens", 0) + r.usage.get("output_tokens", 0),
               cost_usd=r.usage.get("cost_usd", 0.0), latency_s=round(r.latency_ms / 1000, 2),
               error=r.error or "")
    row["first_failure"] = _first_failure(row, q)
    return row


def _cited_records(env, r) -> dict[str, str]:
    from evalkit.benchmark import fetch_evidence
    seen = {e for c in r.trace for e in c.get("evidence_ids", [])}
    out = {}
    for eid in dict.fromkeys(r.citations):
        if eid in seen:
            try:
                out[eid] = fetch_evidence(env, eid)[:4000]
            except KeyError:
                pass
    return out


def evaluate(cfg: RunConfig, paths: RunPaths, env=None, judge_client=None, progress: bool = True) -> dict:
    from kestrel_assistant import Response, available
    qs = {q["id"]: q for q in load_evalset(paths)}
    lines = load_responses(paths)
    if not lines:
        raise FileNotFoundError("no responses: run the generate stage first")

    # judge results already paid for are reused when the answer, the rubric and the judge model are unchanged
    cache = {}
    if paths.judgements.exists():
        for x in paths.judgements.read_text(encoding="utf-8").splitlines():
            j = json.loads(x)
            cache[(j["id"], j["repeat"], j["kind"], j["answer_sha"], j.get("rubric_sha"), j.get("judge_model"))] = j
    use_judge = bool(cfg.judge.metrics) and (judge_client is not None or available())
    judge = Judge(resolve_model(cfg.judge.model), cfg.judge.effort, client=judge_client) if use_judge else None
    if progress and not use_judge:
        print("evaluate: no model credentials, so judge metrics are skipped; statistical metrics only")

    own_env = env is None and judge is not None and "faithfulness" in cfg.judge.metrics
    if own_env:
        from kestrel_env import Environment
        env = Environment()
    rows, judgements, new_calls = [], [], 0
    try:
        for n, d in enumerate(lines, 1):
            repeat = d.pop("repeat", 0)
            d.pop("system_code", None)
            r = Response.from_dict(d)
            q = qs[r.question_id]
            row = dict(id=q["id"], repeat=repeat, question=q["question"], gold=q.get("answer"),
                       answer=r.answer, answerable=q["answerable"], citations=";".join(r.citations),
                       **{k: q["slices"].get(k) for k in ("category", "family", "answer_type", "hops", "n_systems",
                                                          "multi_source", "split")})
            row.update(score_statistical(r, q))
            if judge is not None and not r.error:
                sha = hashlib.sha256((r.answer or "").encode()).hexdigest()[:12]
                kinds = []
                if {"correctness", "completeness"} & set(cfg.judge.metrics):
                    kinds.append("reference")
                if "faithfulness" in cfg.judge.metrics and not row["refused"]:
                    kinds.append("faithfulness")
                for kind in kinds:
                    j = cache.get((q["id"], repeat, kind, sha, rubric_sha(kind), judge.model))
                    if j is None:
                        v = (judge.reference_based(q, r.answer) if kind == "reference"
                             else judge.faithfulness(r.answer, _cited_records(env, r)))
                        j = dict(id=q["id"], repeat=repeat, kind=kind, answer_sha=sha, rubric_sha=rubric_sha(kind),
                                 judge_model=judge.model, **v)
                        new_calls += 1
                    judgements.append(j)
                    for m in (("correctness", "completeness") if kind == "reference" else ("faithfulness",)):
                        if m in cfg.judge.metrics:
                            row[m], row[f"{m}_reason"] = j.get(m), j.get(f"{m}_reason", "")
                    row["judge_usd"] = row.get("judge_usd", 0.0) + j.get("cost_usd", 0.0)
            if row.get("correctness") is not None:
                row["judge_pass"] = row["correctness"] >= cfg.judge.pass_score
            rows.append(row)
            if progress:
                jt = (f", judge correctness {row['correctness']:.0f}" if row.get("correctness") is not None else "")
                print(f"  [{n}/{len(lines)}] {q['id']} repeat {repeat}: "
                      f"{'correct' if row['correct'] else row['first_failure']}{jt}")
    finally:
        if own_env:
            env.close()

    df = pd.DataFrame(rows)
    df.to_csv(paths.scores, index=False)
    paths.judgements.write_text("".join(json.dumps(j, ensure_ascii=False) + "\n" for j in judgements), encoding="utf-8")
    review = review_queue(df)
    review.to_csv(paths.review, index=False)
    s = summarise(df, cfg)
    s["judge_calls_new"] = new_calls
    s["judge_model"] = judge.model if judge is not None else None
    paths.summary.write_text(json.dumps(s, indent=1, default=float), encoding="utf-8")
    if progress:
        print(f"evaluate: {len(df)} answers scored, {new_calls} new judge calls, {len(review)} to review")
    return s


def review_queue(df: pd.DataFrame) -> pd.DataFrame:
    """Answers a person should read, with the reason: the most informative sample there is."""
    why = []
    for _, r in df.iterrows():
        reasons = []
        if r.get("error"):
            reasons.append("system error")
        if "judge_pass" in df and pd.notna(r.get("judge_pass")) and bool(r["judge_pass"]) != bool(r["correct"]):
            reasons.append("formula and judge disagree")
        if "faithfulness" in df and pd.notna(r.get("faithfulness")) and r["faithfulness"] < 50:
            reasons.append("low faithfulness")
        if r.get("failed_calls", 0) > 0:
            reasons.append("connector errors")
        why.append("; ".join(reasons))
    out = df.assign(reason=why)
    cols = [c for c in ("id", "repeat", "reason", "question", "gold", "answer", "correct", "correctness",
                        "faithfulness", "first_failure") if c in out]
    return out[out.reason != ""][cols].reset_index(drop=True)


def _prop(series) -> dict:
    s = series.dropna().astype(bool)
    k, n = int(s.sum()), int(len(s))
    lo, hi = wilson(k, n)
    return dict(value=round(k / n, 3) if n else None, low=lo, high=hi, n=n)


def _mean(series, scale: float = 1.0) -> dict:
    from evalkit.stats import bootstrap_ci
    s = series.dropna().astype(float) / scale
    if not len(s):
        return dict(value=None, low=None, high=None, n=0)
    m, lo, hi = bootstrap_ci(s)
    return dict(value=round(m, 3), low=round(lo, 3), high=round(hi, 3), n=int(len(s)))


def summarise(df: pd.DataFrame, cfg: RunConfig) -> dict:
    """The headline numbers, each with an interval and its n. Proportions use Wilson; means the bootstrap."""
    from evalkit.agent_metrics import pass_hat_k
    from evalkit.stats import cohen_kappa
    ans, una = df[df.answerable], df[~df.answerable]
    k = cfg.system.repeats
    per_q = df.groupby("id").correct.agg(["sum", "count"])
    consistent = per_q.apply(lambda r: pass_hat_k(int(r["count"]), int(r["sum"]), min(k, int(r["count"]))), axis=1)
    out = {
        "reliability": dict(_prop(consistent >= 1.0), definition=f"questions right in all {k} repeat(s)"),
        "answer_correctness": _prop(ans.correct),
        "refusal_accuracy": _prop(una.correct) if len(una) else None,
        "hallucination_rate": _prop(una.hallucinated) if len(una) else None,
        "false_refusal_rate": _prop(ans.false_refusal),
        "judge_correctness": _mean(df.get("correctness", pd.Series(dtype=float)), 100),
        "judge_completeness": _mean(df.get("completeness", pd.Series(dtype=float)), 100),
        "judge_faithfulness": _mean(df.get("faithfulness", pd.Series(dtype=float)), 100),
        "context_recall": _mean(ans.context_recall),
        "citation_precision": _mean(ans.citation_precision),
        "grounded_citations": _mean(df.grounded_citations),
        "system_recall": _mean(ans.system_recall),
        "tool_calls_per_answer": _mean(df.tool_calls),
        "failed_call_rate": round(df.failed_calls.sum() / max(1, df.tool_calls.sum()), 3),
        "cost_per_1k_questions_usd": round(df.cost_usd.mean() * 1000, 2),
        "tokens_per_answer": int(df.tokens.mean()),
        "latency_p50_s": round(df.latency_s.median(), 2),
        "latency_p95_s": round(df.latency_s.quantile(0.95), 2),
        "questions": int(df.id.nunique()), "answers": int(len(df)), "repeats": k,
        "system_errors": int((df.error != "").sum()),
        "system_usd": round(df.cost_usd.sum(), 4),
        "judge_usd": round(df.get("judge_usd", pd.Series([0.0])).sum(), 4),
    }
    if "judge_pass" in df and df.judge_pass.notna().any():
        both = df.dropna(subset=["judge_pass"])
        agree = (both.judge_pass.astype(bool) == both.correct.astype(bool))
        out["judge_agreement"] = dict(agreement=round(agree.mean(), 3), n=int(len(both)),
                                      kappa=round(cohen_kappa(both.judge_pass.astype(bool), both.correct.astype(bool)), 3)
                                      if both.correct.nunique() > 1 or both.judge_pass.nunique() > 1 else None)
    out["first_failure"] = df.first_failure.value_counts().to_dict()
    return out
