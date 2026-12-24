"""Small, consistent charts for the notebooks: thin marks, quiet axes, direct labels, one colour per run."""
from __future__ import annotations

import matplotlib.pyplot as plt

SERIES = ["#257de0", "#f47230", "#00b894"]      # validated colour-blind-safe slots; at most three per chart
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def style(ax, title: str = "", xlabel: str = "", ylabel: str = ""):
    ax.set_title(title, loc="left", fontsize=11, color=TEXT)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    return ax


def grouped_bars(table, value_cols: list[str], label_col: str, title: str, ylabel: str = "", ax=None,
                 fmt: str = "{:.0%}"):
    """One group per row of `table`, one bar per column in `value_cols` (at most three), values labelled."""
    if len(value_cols) > len(SERIES):
        raise ValueError("at most three series per chart; facet or fold the rest")
    ax = ax or plt.subplots(figsize=(8, 3.6))[1]
    n, width = len(value_cols), 0.8 / len(value_cols)
    xs = range(len(table))
    for i, col in enumerate(value_cols):
        pos = [x + (i - (n - 1) / 2) * width for x in xs]
        bars = ax.bar(pos, table[col], width=width - 0.04, color=SERIES[i], label=col)
        for b, v in zip(bars, table[col]):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), fmt.format(v), ha="center", va="bottom",
                    fontsize=8, color=TEXT)
    ax.set_xticks(list(xs), table[label_col])
    if n > 1:
        ax.legend(frameon=False, fontsize=9, ncols=n, loc="upper left", bbox_to_anchor=(0, -0.12))
    return style(ax, title, "", ylabel)
