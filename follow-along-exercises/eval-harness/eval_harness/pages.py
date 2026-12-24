"""The readout's HTML pages: plain, self-contained files that open from disk and need no server."""
from __future__ import annotations

import html
import json

import pandas as pd

CSS = """
body{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;color:#191919;max-width:1100px;margin:24px auto;padding:0 16px;line-height:1.45}
h1{font-size:22px;margin-bottom:4px} h2{font-size:17px;margin-top:28px;border-bottom:1px solid #e6e6e6;padding-bottom:4px}
.muted{color:#666666;font-size:13px} table{border-collapse:collapse;margin:8px 0;font-size:13px}
th,td{border-bottom:1px solid #e6e6e6;padding:5px 9px;text-align:left;vertical-align:top}
th{background:#f6f8fa;font-weight:600} td.num{text-align:right;font-variant-numeric:tabular-nums}
.ok{color:#00805a;font-weight:600} .bad{color:#c0392b;font-weight:600} .open{color:#9a6700;font-weight:600}
img{max-width:100%;margin:6px 0} code,pre{font:12px ui-monospace,Menlo,monospace;background:#f6f8fa}
pre{padding:8px;white-space:pre-wrap;word-break:break-word;max-height:240px;overflow:auto}
.gold{background:#e3f6ee} nav a{margin-right:14px}
.scroll{overflow-x:auto} td.text{min-width:12em}
"""

e = lambda x: html.escape("" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x))


def page(title: str, body: str) -> str:
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>'
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def fmt(v, kind: str = "") -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "–"
    if kind == "pct":
        return f"{v:.0%}"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return f"{v:.3g}" if abs(v) < 1000 else f"{v:,.0f}"
    return e(v)


TEXT_COLUMNS = {"question", "answer", "reason"}   # long text: kept readable, the table scrolls instead


def table(df: pd.DataFrame, numeric: set[str] = frozenset(), raw_html: set[str] = frozenset()) -> str:
    named = any(str(c).strip() for c in df.columns)       # a two-column card with blank names has no header row
    head = "".join(f"<th>{e(c)}</th>" for c in df.columns) if named else ""
    body = "".join(
        "<tr>" + "".join(
            f'<td class="{"num" if c in numeric else "text" if c in TEXT_COLUMNS else ""}">'
            f'{v if c in raw_html else fmt(v)}</td>' for c, v in row.items())
        + "</tr>" for _, row in df.iterrows())
    return f"<div class=\"scroll\"><table>{f'<thead><tr>{head}</tr></thead>' if head else ''}<tbody>{body}</tbody></table></div>"


def interval(m) -> str:
    if not isinstance(m, dict) or m.get("value") is None:
        return "–"
    ci = f" [{m['low']:.0%}, {m['high']:.0%}]" if m.get("low") is not None else ""
    return f"{m['value']:.0%}{ci} <span class='muted'>n={m['n']}</span>"


def verdict_cell(v: str) -> str:
    cls = {"met": "ok", "not met": "bad"}.get(v, "open")
    return f'<span class="{cls}">{e(v)}</span>'


def trace_page(d: dict, row: dict, q: dict) -> str:
    gold = set(q.get("evidence") or [])
    seen = {x for c in d["trace"] for x in c.get("evidence_ids", [])}
    cites = " ".join(f'<code class="{"gold" if c in gold else ""}">{e(c)}</code>'
                     + ("" if c in seen else " <span class='bad'>(never returned)</span>") for c in d["citations"]) or "–"
    steps = "".join(
        f"<tr><td class='num'>{i}</td><td><code>{e(c['tool'])}</code></td>"
        f"<td><pre>{e(json.dumps(c.get('args', {}), ensure_ascii=False))}</pre></td>"
        f"<td>{'ok' if c.get('ok', True) else '<span class=bad>error</span>'}</td>"
        f"<td>{' '.join(('<code class=gold>' if x in gold else '<code>') + e(x) + '</code>' for x in c.get('evidence_ids', [])[:12])}"
        f"{' …' if len(c.get('evidence_ids', [])) > 12 else ''}</td><td class='num'>{c.get('ms', 0):.0f}</td></tr>"
        for i, c in enumerate(d["trace"], 1))
    reasons = "".join(f"<li><b>{m}</b> {fmt(row.get(m))}: {e(row.get(m + '_reason'))}</li>"
                      for m in ("correctness", "completeness", "faithfulness") if row.get(m + "_reason"))
    u = d.get("usage", {})
    body = f"""<nav><a href="../index.html">Summary</a><a href="../details.html">All questions</a></nav>
<h1>{e(q['id'])} · repeat {e(row.get('repeat', 0))}</h1><p>{e(q['question'])}</p>
<table><tr><th>Gold answer</th><td>{e(q.get('answer') or 'none: the sources do not hold it')}</td></tr>
<tr><th>Answer</th><td>{e(d['answer']) or '–'}</td></tr>
<tr><th>Cited</th><td>{cites} <span class="muted">green: gold evidence</span></td></tr>
<tr><th>Outcome</th><td>{'<span class=ok>correct</span>' if row.get('correct') else '<span class=bad>' + e(row.get('first_failure')) + '</span>'}</td></tr>
<tr><th>Usage</th><td>{u.get('turns', '–')} model turns, {len(d['trace'])} connector calls, {u.get('input_tokens', 0) + u.get('output_tokens', 0):,} tokens,
USD {u.get('cost_usd', 0):.4f}, {d['latency_ms'] / 1000:.1f} s</td></tr>
{f"<tr><th>Error</th><td class=bad>{e(d['error'])}</td></tr>" if d.get('error') else ''}</table>
{f'<h2>Judge</h2><ul>{reasons}</ul>' if reasons else ''}
<h2>Trajectory: every connector call, in order</h2>
<table><thead><tr><th>#</th><th>tool</th><th>arguments</th><th>result</th><th>evidence ids returned</th><th>ms</th></tr></thead>
<tbody>{steps or '<tr><td colspan=6>no connector calls</td></tr>'}</tbody></table>"""
    return page(f"Trace {q['id']}", body)
