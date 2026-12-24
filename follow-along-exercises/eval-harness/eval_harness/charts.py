"""The readout's charts. One question per chart, at most three series, thin marks, quiet axes, direct labels."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

SERIES = ["#257de0", "#f47230", "#00b894"]
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

QUALITY = [("reliability", "reliability"), ("answer_correctness", "answer correctness"),
           ("judge_correctness", "judge: correctness"), ("judge_completeness", "judge: completeness"),
           ("judge_faithfulness", "judge: faithfulness"), ("context_recall", "context recall"),
           ("citation_precision", "citation precision")]


def _style(ax, title="", xlabel="", ylabel=""):
    ax.set_title(title, loc="left", fontsize=11, color=TEXT)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.set_axisbelow(True)


def _save(fig, path: Path) -> str:
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return path.name


def headline(summary: dict, previous: dict | None, path: Path) -> str:
    """Quality metrics with their 95% intervals; the previous run beside them when there is one."""
    rows = [(label, summary.get(key)) for key, label in QUALITY if isinstance(summary.get(key), dict)
            and summary[key].get("value") is not None]
    fig, ax = plt.subplots(figsize=(7, 0.45 * len(rows) + 1.2))
    runs = [("this run", summary, SERIES[0])] + ([("previous run", previous, SERIES[1])] if previous else [])
    h = 0.8 / len(runs)
    for j, (name, s, colour) in enumerate(runs):
        for i, (label, _) in enumerate(rows):
            key = next(k for k, lab in QUALITY if lab == label)
            m = s.get(key) if s else None
            if not isinstance(m, dict) or m.get("value") is None:
                continue
            y = i + (j - (len(runs) - 1) / 2) * h
            ax.barh(y, m["value"], height=h - 0.06, color=colour, label=name if i == 0 else None)
            if m.get("low") is not None:
                ax.plot([m["low"], m["high"]], [y, y], color=MUTED, linewidth=1)
            right = max(m["value"], m.get("high") or 0)
            ax.text(right + 0.015, y, f"{m['value']:.0%}", va="center", fontsize=8, color=TEXT)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.15)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    if len(runs) > 1:
        ax.legend(frameon=False, fontsize=8, ncols=2, loc="upper left", bbox_to_anchor=(0, -0.06))
    _style(ax, "Quality, with 95% intervals (n questions in the table below)")
    return _save(fig, path)


def slices(df: pd.DataFrame, columns: list[str], path: Path) -> str:
    """Correctness of answerable questions per slice, each bar labelled with its number of answers."""
    d = df[df.answerable]
    cols = [c for c in columns if c in d and d[c].notna().any()][:3]
    fig, axes = plt.subplots(1, max(1, len(cols)), figsize=(3.4 * max(1, len(cols)), 2.8), squeeze=False)
    for ax, col in zip(axes[0], cols):
        g = d.groupby(d[col].astype(str)).correct.agg(["mean", "count"])
        bars = ax.bar(g.index, g["mean"], color=SERIES[0], width=0.6)
        for b, (_, r) in zip(bars, g.iterrows()):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{r['mean']:.0%} (n={int(r['count'])})",
                    ha="center", fontsize=7, color=TEXT)
        ax.set_ylim(0, 1.15)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.tick_params(axis="x", rotation=30)
        _style(ax, f"by {col.replace('_', ' ')}", "", "answer correctness" if col == cols[0] else "")
    return _save(fig, path)


def cost_latency(df: pd.DataFrame, path: Path) -> str:
    """Latency and cost per answer, side by side (two charts, never two axes on one)."""
    labels = [f"{r.id}" + (f"·{r.repeat}" if df.repeat.max() > 0 else "") for r in df.itertuples()]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 2.8))
    a.bar(labels, df.latency_s, color=SERIES[0], width=0.6)
    a.axhline(df.latency_s.median(), color=MUTED, linewidth=1, linestyle="--")
    a.text(len(labels) - 0.5, df.latency_s.median(), " p50", va="bottom", ha="right", fontsize=8, color=MUTED)
    _style(a, "Latency per answer", "", "seconds")
    b.bar(labels, df.cost_usd * 1000, color=SERIES[0], width=0.6)
    _style(b, "Cost per answer", "", "USD per 1,000 such answers")
    for ax in (a, b):
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
    return _save(fig, path)


def progression(history: pd.DataFrame, path: Path) -> str:
    """How the headline numbers moved across runs of this use case, oldest first."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 2.8))
    x = range(len(history))
    for colour, (col, label) in zip(SERIES, [("reliability", "reliability"), ("judge_correctness", "judge: correctness"),
                                             ("context_recall", "context recall")]):
        if col in history and history[col].notna().any():
            a.plot(x, history[col], marker="o", markersize=5, linewidth=2, color=colour, label=label)
    a.set_ylim(0, 1.05)
    a.legend(frameon=False, fontsize=8, loc="lower left")
    _style(a, "Quality across runs")
    b.plot(x, history["cost_per_1k_questions_usd"], marker="o", markersize=5, linewidth=2, color=SERIES[0])
    _style(b, "Cost across runs", "", "USD per 1,000 questions")
    for ax in (a, b):
        ax.set_xticks(list(x), history["label"], rotation=30, ha="right", fontsize=7)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
    return _save(fig, path)


def pareto(points: pd.DataFrame, path: Path) -> str:
    """Reliability against cost for every run, labelled with p50 latency; the frontier joined by a line."""
    fig, ax = plt.subplots(figsize=(6, 3.4))
    front = points[points.frontier].sort_values("cost")
    ax.plot(front.cost, front.reliability, color=MUTED, linewidth=1, zorder=1)
    for i, r in enumerate(points.itertuples()):
        ax.scatter(r.cost, r.reliability, s=60, zorder=2, color=SERIES[0] if r.frontier else "white",
                   edgecolors=SERIES[0], linewidths=1.5)
        # below and to the right: a frontier rises to the right, so labels there stay clear of its line
        ax.annotate(f"{r.label}, {r.latency:.1f} s", (r.cost, r.reliability), textcoords="offset points",
                    xytext=(7, -13 - 9 * (i % 2)), fontsize=7, color=TEXT)
    lo, hi = points.cost.min(), points.cost.max()
    ax.set_xlim(max(0, lo - 0.1 * (hi - lo or 1)), hi + 0.6 * (hi - lo or 1))
    ax.set_ylim(0, 1.1)
    ax.grid(color=GRID, linewidth=0.8)
    _style(ax, "Reliability against cost (filled: on the frontier)", "USD per 1,000 questions", "reliability")
    return _save(fig, path)
