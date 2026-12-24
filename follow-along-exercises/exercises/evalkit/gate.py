"""The regression gate (Chapter 10), as a function and as a command a CI job can run.

    python -m evalkit.gate --system mcp-current-system --tier sample --write-baseline   # record the system's own run
    python -m evalkit.gate --system mcp-current-system --tier sample                    # after a change: 1 on a regression

The gate's baseline is the system's own earlier run: it catches a change that made the system worse. Comparing
the system with the market baseline (mcp-baseline, direct tool calling) is a separate check, made in notebooks 05
to 10 when deciding whether the design is worth adopting.

Tiers follow the book, sized for a system that pays per question: sample (the 5 questions of the notebooks,
every commit), smoke (20 stratified dev questions, every pull request), standard (the dev split, nightly) and
full (the test split, before release). A model system uses the least costly model available unless --model
or KESTREL_MODEL names one; the model is part of the run's name, so saved runs are reused only for that model.
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from pathlib import Path

GATED = ["answer_correctness", "refusal_accuracy", "context_recall"]     # higher is better
DEFAULT_BASELINE = Path(__file__).resolve().parents[1] / "outputs" / "ci" / "baseline.json"


def regressions(current, baseline, tolerance=0.02):
    """Metrics that dropped by more than `tolerance` against the baseline (book listing).

    `tolerance` may be one number or a dictionary with one tolerance per metric.
    """
    tol = tolerance if isinstance(tolerance, dict) else {m: tolerance for m in baseline}
    return {m: (baseline[m], current.get(m, 0.0))
            for m in baseline
            if current.get(m, 0.0) < baseline[m] - tol.get(m, 0.02)}


def tolerances_from_runs(summaries: list[dict], metrics=GATED, factor: float = 2.0, floor: float = 0.01) -> dict:
    """Tolerance per metric from repeated runs of the same version: `factor` standard deviations of the noise."""
    out = {}
    for m in metrics:
        vals = [s[m] for s in summaries if s.get(m) is not None]
        sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
        out[m] = round(max(floor, factor * sd), 3)
    return out


def smoke_ids(n: int = 20, seed: int = 0) -> list[str]:
    """A fixed, stratified sample of dev questions: every category is represented."""
    from kestrel_env import questions
    by_cat: dict[str, list[str]] = {}
    for q in questions("dev"):
        by_cat.setdefault(q["category"], []).append(q["id"])
    rng = random.Random(seed)
    picked, cats = [], sorted(by_cat)
    for c in cats:
        rng.shuffle(by_cat[c])
    while len(picked) < n and any(by_cat.values()):
        for c in cats:
            if by_cat[c] and len(picked) < n:
                picked.append(by_cat[c].pop())
    return sorted(picked)


TIERS = ["sample", "smoke", "standard", "full"]


def tier_questions(tier: str) -> tuple[str | None, list[str] | None]:
    from .harness import SAMPLE
    return {"sample": ("dev", SAMPLE), "smoke": ("dev", smoke_ids()), "standard": ("dev", None),
            "full": ("test", None)}[tier]


def evaluate(system: str, tier: str, env=None, **options) -> dict:
    from kestrel_env import Environment
    from .harness import get_run, score, summary
    split, ids = tier_questions(tier)
    if system.startswith(("mcp-", "agent")) and not options.get("model"):
        from kestrel_assistant import cheapest_model
        options["model"] = cheapest_model()
    own = env is None
    env = env or Environment()
    try:
        return summary(score(get_run(env, system, split=split, ids=ids, **options)))
    finally:
        if own:
            env.close()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Fail when evaluation scores regress against the baseline.")
    ap.add_argument("--system", default="mcp-current-system")
    ap.add_argument("--tier", choices=TIERS, default="sample")
    ap.add_argument("--model", default=None, help="model for a model system (default: the least costly available)")
    ap.add_argument("--effort", default=None, help="effort for a model system (default: medium)")
    ap.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    ap.add_argument("--write-baseline", action="store_true", help="record this run as the new baseline")
    ap.add_argument("--tolerance", type=float, default=None, help="one tolerance for every metric")
    a = ap.parse_args(argv)

    options = {k: v for k, v in dict(model=a.model, effort=a.effort).items() if v}
    scores = evaluate(a.system, a.tier, **options)
    current = {m: scores[m] for m in GATED}
    if a.write_baseline:
        a.baseline.parent.mkdir(parents=True, exist_ok=True)
        old = json.loads(a.baseline.read_text()) if a.baseline.exists() else {}
        a.baseline.write_text(json.dumps(dict(system=a.system, tier=a.tier, metrics=current,
                                              tolerances=old.get("tolerances", {m: 0.02 for m in GATED})), indent=1))
        print(f"baseline written: {a.system} on {a.tier}: {current}")
        return 0
    base = json.loads(a.baseline.read_text())
    tol = a.tolerance if a.tolerance is not None else base.get("tolerances", 0.02)
    failed = regressions(current, base["metrics"], tol)
    print(f"{a.system} on {a.tier} vs baseline {base['system']}: {current}")
    if failed:
        print(f"Eval regression: {failed}")
        return 1
    print("No regressions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
