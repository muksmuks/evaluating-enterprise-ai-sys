"""Reporting (Chapter 9): run records, side-by-side comparison, slices, and the Pareto frontier."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

import pandas as pd

from .harness import OUTPUTS, benchmark_version, system_fingerprint
from .stats import bootstrap_ci

RECORDS = OUTPUTS / "run-records"


@dataclass
class EvalRun:
    run_id: str
    system_version: str        # git commit or release tag
    model: str                 # generator and judge model versions
    benchmark: str             # name and frozen snapshot version
    config: dict               # prompts, retrieval settings, tools enabled
    scores: dict               # metric name -> value
    traces_uri: str            # where per-question traces are stored
    started_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc))


def record_run(run_name: str, responses, scores: dict, model: str = "none (deterministic)") -> EvalRun:
    """Build and save the run record that makes a score traceable."""
    first = responses[0]
    rec = EvalRun(run_id=run_name, system_version=f"{first.system}@{system_fingerprint()}", model=model,
                  benchmark=f"kestrelmark-1.0@{benchmark_version()}", config=first.config, scores=scores,
                  traces_uri=f"exercises/outputs/runs/{getattr(responses, 'name', run_name)}.jsonl")
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / f"{run_name}.json").write_text(json.dumps(asdict(rec), indent=1, default=str), encoding="utf-8")
    return rec


def load_records() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(RECORDS.glob("*.json"))]


# ------------------------------------------------------------------ comparisons
def side_by_side(summaries: dict[str, dict]) -> pd.DataFrame:
    """Metric by metric, one column per run."""
    return pd.DataFrame(summaries)


def changed_questions(a: pd.DataFrame, b: pd.DataFrame, metric: str = "correct") -> pd.DataFrame:
    """Questions whose outcome changed between run A and run B, regressions first."""
    m = a[["id", "category", "question", metric, "answer"]].merge(
        b[["id", metric, "answer"]], on="id", suffixes=("_a", "_b"))
    m = m[m[f"{metric}_a"] != m[f"{metric}_b"]].copy()
    m["change"] = m.apply(lambda r: "regressed" if r[f"{metric}_a"] and not r[f"{metric}_b"] else "improved", axis=1)
    return m.sort_values(["change", "id"], ascending=[False, True]).reset_index(drop=True)


def by_slice(df: pd.DataFrame, column: str, metric: str = "correct", answerable_only: bool = True) -> pd.DataFrame:
    """Mean of a metric per slice, with a 95% bootstrap interval and the number of questions."""
    d = df[df.answerable] if answerable_only else df
    rows = []
    for key, g in d.groupby(column):
        mean, lo, hi = bootstrap_ci(g[metric].astype(float))
        rows.append({column: key, metric: round(mean, 3), "ci_low": round(lo, 3), "ci_high": round(hi, 3),
                     "questions": len(g)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ the Pareto frontier
def pareto_frontier(points: pd.DataFrame, maximise: str = "reliability",
                    minimise: tuple[str, ...] = ("cost", "latency"), tolerance: dict | None = None) -> pd.Series:
    """True for each configuration that no other beats on every measure at once.

    B dominates A if B is at least as good on every measure and strictly better on one.
    `tolerance` treats differences no larger than it as ties, e.g. {"latency": 0.02}: without it,
    a few milliseconds of timing noise can decide which configuration is "dominated".
    """
    tol = tolerance or {}
    def dominates(b, a):
        t = lambda m: tol.get(m, 0.0)
        no_worse = b[maximise] >= a[maximise] - t(maximise) and all(b[m] <= a[m] + t(m) for m in minimise)
        better = b[maximise] > a[maximise] + t(maximise) or any(b[m] < a[m] - t(m) for m in minimise)
        return no_worse and better
    rows = points.to_dict("records")
    return pd.Series([not any(dominates(b, a) for b in rows if b is not a) for a in rows], index=points.index)
