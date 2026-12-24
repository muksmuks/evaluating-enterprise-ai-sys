"""Statistics for evaluation (Chapters 5, 9 and 10): how sure can you be about a score?

    standard_error      sampling noise of an accuracy on N questions
    bootstrap_ci        a confidence interval for any metric, by resampling questions
    paired_bootstrap    is version B better than A on the same questions?
    cohen_kappa         agreement between two graders, corrected for chance
"""
from __future__ import annotations

import math
import random


def standard_error(p: float, n: int) -> float:
    """sqrt(p (1 - p) / N): for N = 200 and p = 0.8, about 0.028."""
    return math.sqrt(p * (1 - p) / n) if n else float("nan")


def bootstrap_ci(values, n_resamples: int = 2000, level: float = 0.95, seed: int = 0) -> tuple[float, float, float]:
    """(mean, low, high): resample the questions with replacement and read off the percentiles."""
    vals = [float(v) for v in values]
    if not vals:
        return (float("nan"),) * 3
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(vals, k=len(vals))) / len(vals) for _ in range(n_resamples))
    lo = means[int((1 - level) / 2 * n_resamples)]
    hi = means[int((1 + level) / 2 * n_resamples) - 1]
    return sum(vals) / len(vals), lo, hi


def paired_bootstrap(a, b, n_resamples: int = 5000, seed: int = 0) -> dict:
    """Compare two systems on the same questions. a and b are per-question scores in the same order.

    Resampling *pairs* keeps each question's difficulty in both arms, which makes the test far more
    sensitive than comparing two independent intervals.
    """
    pairs = list(zip([float(x) for x in a], [float(x) for x in b]))
    if not pairs:
        raise ValueError("no paired scores")
    rng = random.Random(seed)
    diff = sum(y - x for x, y in pairs) / len(pairs)
    diffs = sorted(sum(y - x for x, y in rng.choices(pairs, k=len(pairs))) / len(pairs) for _ in range(n_resamples))
    p_not_better = sum(d <= 0 for d in diffs) / n_resamples
    return dict(mean_difference=round(diff, 4), ci_low=round(diffs[int(0.025 * n_resamples)], 4),
                ci_high=round(diffs[int(0.975 * n_resamples) - 1], 4),
                share_of_resamples_b_not_better=round(p_not_better, 4),
                changed=sum(x != y for x, y in pairs), questions=len(pairs))


def cohen_kappa(a, b) -> float:
    """(p_o - p_e) / (1 - p_e) for two lists of labels on the same items."""
    a, b = list(a), list(b)
    n = len(a)
    if n == 0 or n != len(b):
        raise ValueError("need two label lists of the same, non-zero length")
    labels = set(a) | set(b)
    p_o = sum(x == y for x, y in zip(a, b)) / n
    p_e = sum((a.count(lab) / n) * (b.count(lab) / n) for lab in labels)
    return 1.0 if p_e == 1 else (p_o - p_e) / (1 - p_e)
