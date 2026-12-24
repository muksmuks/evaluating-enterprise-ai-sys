"""The evaluation harness (Chapters 1, 5 and 9): run a system over questions, keep every response, score them.

Runs are saved under exercises/outputs/runs/, one JSON line per response, with a
small metadata file. Later notebooks reuse a saved run instead of running the
system again, as long as the system, its options, the questions and the frozen
benchmark are all unchanged. That is how the exercises build on each other.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import pandas as pd

from kestrel_env import REPO, questions as load_questions
from kestrel_assistant import Response, make_system

from .answers import score_answer
from .retrieval import score_retrieval
from .slices import add_slices

OUTPUTS = REPO / "exercises" / "outputs"
RUNS = OUTPUTS / "runs"


def benchmark_version() -> str:
    """A short fingerprint of the frozen benchmark: the hash of MANIFEST.json."""
    return hashlib.sha256((REPO / "MANIFEST.json").read_bytes()).hexdigest()[:12]


def system_fingerprint() -> str:
    """A hash of the system and environment code: edit either, and saved runs are no longer reused."""
    h = hashlib.sha256()
    for folder in (REPO / "system-under-evaluation" / "kestrel_assistant", REPO / "system-under-evaluation" / "kestrel_mcp",
                   REPO / "data-and-domain" / "kestrel_env"):
        for p in sorted(folder.glob("*.py")):
            h.update(p.read_bytes())
    return h.hexdigest()[:12]


# The five dev questions the model notebooks (05, 06, 09, 10) run, one of each kind: a fact from chat, a question
# with no answer, a two-hop customer question, a three-hop people question and the cross-system question of
# notebook 04b. Five keeps a notebook's cost to cents; it also keeps every interval wide, which the notebooks say.
SAMPLE = ["Q0002", "Q0024", "Q0052", "Q0109", "Q0220"]
SYSTEMS_UNDER_TEST = ("mcp-current-system", "mcp-baseline")   # the workbench, with code in a sandbox or one tool per call


def require_model(plan: dict[str, int]) -> str:
    """For notebooks that evaluate the MCP agents: get a model (asking for a key if none is set), print the
    model chosen and a cost estimate for the plan, and return the model id. Stops the notebook without one."""
    from kestrel_assistant import cheapest_model, ensure_model, estimate_cost
    if not ensure_model():
        raise RuntimeError("This notebook evaluates the MCP agents, so it needs a language model. "
                           "See MODEL-SETUP.md, then run this cell again.")
    model = cheapest_model()
    print(estimate_cost(plan, model))
    return model


def select(split: str | None = None, ids: list[str] | None = None, limit: int | None = None) -> list[dict]:
    qs = load_questions(split)
    if ids is not None:
        wanted = set(ids)
        qs = [q for q in qs if q["id"] in wanted]
    return qs[:limit] if limit else qs


def run_system(system, qs: list[dict], name: str | None = None, repeat: int = 0, save: bool = True,
               progress: bool = True) -> list[Response]:
    """Answer every question; a failure in one question is recorded, not raised."""
    out = []
    started = time.time()
    for i, q in enumerate(qs, 1):
        run_id = f"{name or system.name}:{q['id']}:{repeat}"
        try:
            r = system.answer(q, run_id=run_id)
        except Exception as e:  # noqa: BLE001 - one broken question must not stop a benchmark
            r = Response(q["id"], q["question"], "", True, 0.0, [], [], system.env.calls(run_id), {}, 0.0,
                         system.name, error=f"{type(e).__name__}: {e}")
        out.append(r)
        if progress and (i % 50 == 0 or i == len(qs)):
            print(f"  {system.name}: {i}/{len(qs)} questions, {time.time() - started:.0f} s")
    failed = [r.question_id for r in out if r.error]
    if failed:
        print(f"  warning: {len(failed)} questions raised an error, e.g. {failed[0]}: {out[[r.question_id for r in out].index(failed[0])].error[:120]}")
    if save and name:
        save_run(name, out, dict(system=system.name, config=out[0].config if out else {},
                                 environment=getattr(system.env, "options", {})))
    return out


def save_run(name: str, responses: list[Response], meta: dict) -> None:
    RUNS.mkdir(parents=True, exist_ok=True)
    with (RUNS / f"{name}.jsonl").open("w", encoding="utf-8") as f:
        for r in responses:
            f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n")
    meta = dict(meta, name=name, benchmark=benchmark_version(), system_code=system_fingerprint(), questions=[r.question_id for r in responses],
                saved_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    (RUNS / f"{name}.meta.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")


def load_run(name: str) -> list[Response]:
    path = RUNS / f"{name}.jsonl"
    return [Response.from_dict(json.loads(x)) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def run_key(system_name: str, split: str | None, ids, options: dict, repeat: int, env_options: dict) -> str:
    key = json.dumps(dict(system=system_name, split=split, ids=ids, options=options, repeat=repeat,
                          env=env_options, code=system_fingerprint()), sort_keys=True, default=str)
    return hashlib.sha256(key.encode()).hexdigest()[:8]


class Run(list):
    """A list of responses that also knows its saved name (exercises/outputs/runs/<name>.jsonl)."""

    def __init__(self, responses, name: str):
        super().__init__(responses)
        self.name = name


def get_run(env, system_name: str, split: str | None = "dev", ids: list[str] | None = None,
            limit: int | None = None, repeat: int = 0, rerun: bool = False, **options) -> list[Response]:
    """A saved run if one matches exactly, otherwise a fresh one (which is then saved).

    The run's name records what produced it, e.g. search-v3_dev_k=10_1a2b3c4d.
    """
    env_options = getattr(env, "options", {})
    tag = "_".join(f"{k}={v}" for k, v in sorted(options.items()))
    key = run_key(system_name, split, ids, options, repeat, env_options) + (f"-{limit}" if limit else "")
    name = "_".join(x for x in (system_name, split or "all", tag, key) if x)
    meta = RUNS / f"{name}.meta.json"
    if not rerun and meta.exists() and json.loads(meta.read_text())["benchmark"] == benchmark_version():
        return Run(load_run(name), name)
    qs = select(split, ids, limit)
    system = make_system(system_name, env, **options)
    return Run(run_system(system, qs, name=name, repeat=repeat), name)


def score(responses: list[Response], qs: list[dict] | None = None) -> pd.DataFrame:
    """One row per question: its slices, answer metrics, retrieval metrics and cost."""
    by_id = {q["id"]: q for q in (qs or load_questions())}
    rows = []
    for r in responses:
        q = by_id[r.question_id]
        row = dict(id=q["id"], system=r.system, question=q["question"], answer=r.answer, confidence=r.confidence,
                   tool_calls=r.usage.get("tool_calls", len(r.trace)), latency_ms=r.latency_ms,
                   cost_usd=r.usage.get("cost_usd", 0.0), tokens=r.usage.get("input_tokens", 0)
                   + r.usage.get("output_tokens", 0), context_chars=r.usage.get("context_chars", 0),
                   errors=sum(not c.get("ok", True) for c in r.trace), failed=bool(r.error))
        row.update(score_answer(r, q))
        row.update(score_retrieval(r, q))
        rows.append(row)
    return add_slices(pd.DataFrame(rows), by_id)


def summary(df: pd.DataFrame) -> dict:
    """The headline numbers for one run (the book's first panel, plus refusal behaviour)."""
    ans, una = df[df.answerable], df[~df.answerable]
    out = {
        "answer_correctness": round(ans.correct.mean(), 3),          # answerable questions answered correctly
        "refusal_accuracy": round(una.correct.mean(), 3) if len(una) else None,  # unanswerable declined
        "overall_accuracy": round(df.correct.mean(), 3),
        "hallucination_rate": round(una.hallucinated.mean(), 3) if len(una) else None,
        "false_refusal_rate": round(ans.false_refusal.mean(), 3),
        "context_recall": round(ans.context_recall.mean(), 3),
        "citation_precision": round(ans.citation_precision.dropna().mean(), 3)
        if ans.citation_precision.notna().any() else None,
        "tool_calls_per_question": round(df.tool_calls.mean(), 2),
        "latency_p50_ms": round(df.latency_ms.median(), 1),
        "latency_p95_ms": round(df.latency_ms.quantile(0.95), 1),
        "cost_per_1k_questions_usd": round(df.cost_usd.mean() * 1000, 2),
        "questions": int(len(df)),
    }
    return {k: (float(v) if v is not None and k != "questions" else v) for k, v in out.items()}
