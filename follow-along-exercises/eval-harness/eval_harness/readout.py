"""Stage 4, readout: turn the scores into pages people read, for three audiences.

Output (4-readout/)
  index.html          the summary: run card, verdict against targets, headline metrics with intervals, where it
                      fails (slices and first failures), cost and latency, judge agreement, what changed since the
                      previous run, progression across runs and the reliability-cost frontier
  details.html        the drill-down: one row per answer with every metric, linked to its trace
  traces/<id>-<k>.html one page per answer: question, gold, answer, citations, judge reasons, every connector call
  report.md           a one-page summary to paste into a release note or a ticket
  *.png               the charts the pages show

Why: executives need the verdict and the trend, product owners the slices that map to their users, engineers
the trace of the answer that broke. Each page answers one of those questions, and links down to the next.
"""
from __future__ import annotations

import json

import pandas as pd

from . import charts
from .config import RunConfig, RunPaths
from .evaluate import METRICS
from .generate import load_responses
from .pages import e, fmt, interval, page, table, trace_page, verdict_cell
from .prepare import load_evalset
from .publish import headline, load_history, run_label

LOWER_IS_BETTER = {"cost_per_1k_questions_usd", "latency_p50_s", "latency_p95_s", "hallucination_rate",
                   "false_refusal_rate", "failed_call_rate", "tokens_per_answer", "tool_calls_per_answer"}


def verdicts(summary: dict, targets: dict) -> dict:
    """met, not met, or undecided: a target counts as met only when the whole 95% interval clears it."""
    out = {}
    for metric, target in targets.items():
        m = summary.get(metric)
        value, low, high = ((m.get("value"), m.get("low"), m.get("high")) if isinstance(m, dict) else (m, m, m))
        if value is None:
            out[metric] = dict(target=target, value=None, verdict="not measured")
            continue
        low, high = (value if low is None else low), (value if high is None else high)
        if metric in LOWER_IS_BETTER:
            v = "met" if high <= target else "not met" if low > target else "undecided at this n"
        else:
            v = "met" if low >= target else "not met" if high < target else "undecided at this n"
        out[metric] = dict(target=target, value=value, low=low, high=high, verdict=v)
    return out


def _history_frame(cfg: RunConfig, paths: RunPaths, current: dict, label: str, evalset_sha: str) -> pd.DataFrame:
    rows = [r for r in load_history(paths) if r["dataset"].get("evalset_sha256") == evalset_sha
            and r["run_id"] != paths.root.name]
    rows = [dict(r["headline"], run_id=r["run_id"], label=r["label"], date=r["published_at"][:10],
                 scores=r["files"]["scores"]) for r in rows]
    rows.append(dict(headline(current), run_id=paths.root.name, label=label, date="this run",
                     scores=str(paths.scores.relative_to(paths.use_case))))
    return pd.DataFrame(rows)


def _previous(cfg: RunConfig, hist: pd.DataFrame) -> pd.Series | None:
    earlier = hist.iloc[:-1]
    if cfg.readout.compare_with == "none" or earlier.empty:
        return None
    if cfg.readout.compare_with == "previous":
        return earlier.iloc[-1]
    match = earlier[earlier.run_id == cfg.readout.compare_with]
    return match.iloc[-1] if len(match) else None


def changed_questions(prev: pd.DataFrame, cur: pd.DataFrame) -> pd.DataFrame:
    """Questions whose share of correct repeats changed, regressions first."""
    a, b = prev.groupby("id").correct.mean(), cur.groupby("id").correct.mean()
    both = pd.DataFrame({"before": a, "now": b}).dropna()
    both = both[both.before != both.now]
    both["change"] = ["regressed" if n < p else "improved" for p, n in zip(both.before, both.now)]
    return both.sort_values(["change", "now"], ascending=[False, True]).reset_index()


def readout(cfg: RunConfig, paths: RunPaths, progress: bool = True) -> dict:
    out = paths.readout
    (out / "traces").mkdir(exist_ok=True)
    qs = {q["id"]: q for q in load_evalset(paths)}
    df = pd.read_csv(paths.scores, keep_default_na=True)
    df["error"] = df["error"].fillna("")
    summary = json.loads(paths.summary.read_text())
    card = json.loads(paths.dataset_card.read_text())
    system = json.loads(paths.system_card.read_text())
    label = run_label(cfg, system)
    v = verdicts(summary, cfg.readout.targets)

    hist = _history_frame(cfg, paths, summary, label, card["evalset_sha256"])
    prev = _previous(cfg, hist)
    prev_summary = None
    if prev is not None:
        rec = next((r for r in load_history(paths) if r["run_id"] == prev.run_id), None)
        prev_summary = rec["summary"] if rec else None

    # ---- charts
    imgs = dict(headline=charts.headline(summary, prev_summary, out / "headline.png"),
                slices=charts.slices(df, cfg.readout.slices, out / "slices.png"),
                cost=charts.cost_latency(df, out / "cost_latency.png"))
    if len(hist) > 1:
        imgs["progression"] = charts.progression(hist, out / "progression.png")
        from evalkit.report import pareto_frontier
        pts = pd.DataFrame(dict(label=hist.label, reliability=hist.reliability.astype(float),
                                cost=hist.cost_per_1k_questions_usd.astype(float), latency=hist.latency_p50_s.astype(float)))
        pts["frontier"] = pareto_frontier(pts, "reliability", ("cost", "latency"), tolerance={"latency": 0.5})
        imgs["pareto"] = charts.pareto(pts, out / "pareto.png")

    # ---- trace pages
    for d in load_responses(paths):
        row = df[(df.id == d["question_id"]) & (df.repeat == d["repeat"])].iloc[0].to_dict()
        (out / "traces" / f"{d['question_id']}-{d['repeat']}.html").write_text(
            trace_page(d, row, qs[d["question_id"]]), encoding="utf-8")

    # ---- details page (the drill-down)
    det = df.assign(trace=[f'<a href="traces/{i}-{k}.html">trace</a>' for i, k in zip(df.id, df.repeat)])
    cols = [c for c in ("id", "repeat", "trace", "category", "answer_type", "hops", "question", "gold", "answer",
                        "correct", "first_failure", "correctness", "completeness", "faithfulness", "context_recall",
                        "citation_precision", "grounded_citations", "tool_calls", "failed_calls", "system_recall",
                        "tokens", "cost_usd", "latency_s", "error") if c in det]
    legend = "".join(f"<tr><td><code>{k}</code></td><td>{m}</td><td>{e(d)}</td></tr>" for k, (m, d) in METRICS.items())
    (out / "details.html").write_text(page("All answers", f"""<nav><a href="index.html">Summary</a></nav>
<h1>All answers · {e(paths.root.name)}</h1>{table(det[cols], numeric=set(cols) - {"id", "trace", "question", "gold",
"answer", "first_failure", "category", "answer_type", "error"}, raw_html={"trace"})}
<h2>What each column means</h2><table><tr><th>metric</th><th>method</th><th>definition</th></tr>{legend}</table>"""),
        encoding="utf-8")

    # ---- summary page
    run_card = pd.DataFrame([
        ("Run", paths.root.name), ("Label", label), ("Use case", cfg.name),
        ("Dataset", f"{card['version']} · {card['questions']} questions ({card['answerable']} answerable, "
                    f"{card['unanswerable']} unanswerable) · set hash {card['evalset_sha256']}"),
        ("System", f"{system['label']} · {system['server']['kind']} · tools offered: {', '.join(system['tools_offered'])}"),
        ("Skills", (f"{len(sk['skills'])} frozen: {', '.join(sk['skills'])} · store {sk['sha']}"
                    if (sk := system.get("skill_store") or {}).get("sha") else "none: an empty skill store")),
        ("Model and effort", f"{system['model']} at {system['effort']} effort, up to {system['max_turns']} turns, "
                             f"{system['repeats']} repeat(s)"),
        ("Judge", f"{summary.get('judge_model') or 'none'} · metrics {', '.join(cfg.judge.metrics)} · pass at "
                  f"{cfg.judge.pass_score}"),
        ("Fingerprints", f"config {cfg.fingerprint()} · system code {system['system_code']} · harness {system['harness_code']}"),
        ("What this run cost", f"system USD {summary['system_usd']:.4f} · judge USD {summary['judge_usd']:.4f}"),
    ], columns=["", ""])
    tgt = pd.DataFrame([dict(metric=k, target=x["target"], value=fmt(x["value"]),
                             interval=f"[{fmt(x.get('low'))}, {fmt(x.get('high'))}]", verdict=verdict_cell(x["verdict"]))
                        for k, x in v.items()])
    quality = pd.DataFrame([dict(metric=k.replace("_", " "), method=("judge" if k.startswith("judge_") else "statistical"),
                                 value=interval(summary.get(k)),
                                 previous=interval(prev_summary.get(k)) if prev_summary else "–")
                            for k in ("reliability", "answer_correctness", "refusal_accuracy", "hallucination_rate",
                                      "false_refusal_rate", "judge_correctness", "judge_completeness",
                                      "judge_faithfulness", "context_recall", "citation_precision",
                                      "grounded_citations", "system_recall") if summary.get(k) is not None])
    ops = pd.DataFrame([dict(measure=k.replace("_", " "), value=fmt(summary.get(k)),
                             previous=fmt(prev_summary.get(k)) if prev_summary else "–")
                        for k in ("cost_per_1k_questions_usd", "tokens_per_answer", "latency_p50_s", "latency_p95_s",
                                  "failed_call_rate", "system_errors")])
    ff = pd.DataFrame(sorted(((k, v) for k, v in summary["first_failure"].items() if k != "correct"), key=lambda x: -x[1]),
                      columns=["first went wrong at", "answers"])
    ag = summary.get("judge_agreement")
    review = pd.read_csv(paths.review) if paths.review.exists() and paths.review.stat().st_size > 1 else pd.DataFrame()
    changes = ""
    if prev is not None:
        prev_scores = pd.read_csv(paths.use_case / prev.scores)
        ch = changed_questions(prev_scores, df)
        changes = (f"<h2>What changed since {e(prev.label)} ({e(prev.run_id)})</h2>"
                   + (table(ch.round(2)) if len(ch) else "<p>No question changed outcome.</p>"))
    trend = (f"<h2>Across runs</h2><p class='muted'>Every published run of {e(cfg.name)} on this evaluation set, "
             f"oldest first, then this run.</p><img src='{imgs['progression']}'><img src='{imgs['pareto']}'>"
             if "progression" in imgs else "<h2>Across runs</h2><p>This is the first run on this evaluation set: "
             "publish it, and the next run's readout will show the trend and the frontier.</p>")
    body = f"""<nav><a href="details.html">All answers</a><a href="report.md">report.md</a></nav>
<h1>Evaluation readout · {e(cfg.name)}</h1><p class="muted">{e(cfg.description)}</p>
<h2>Run card</h2>{table(run_card)}
<h2>Verdict against targets</h2>
<p class="muted">A target is met only when the whole 95% interval clears it.</p>
{table(tgt, raw_html={"verdict"}) if len(tgt) else "<p>No targets set in the run configuration.</p>"}
<h2>Reliability: is the information need met?</h2><img src="{imgs['headline']}">
{table(quality, raw_html={"value", "previous"})}
<h2>Where it fails</h2><img src="{imgs['slices']}">
<p class="muted">Where each wrong answer first went wrong (Chapter 6):</p>{table(ff) if len(ff) else "<p>No wrong answers.</p>"}
<h2>Cost-performance</h2><img src="{imgs['cost']}">{table(ops)}
<h2>Can the judge be trusted here?</h2>
<p>{f"The judge and the type-aware match agree on {ag['agreement']:.0%} of {ag['n']} answers"
    + (f" (Cohen's kappa {ag['kappa']:.2f})." if ag.get('kappa') is not None else ".") if ag else "No judge in this run."}
Answers to read by hand, with the reason:</p>{table(review) if len(review) else "<p>None.</p>"}
{changes}{trend}"""
    (out / "index.html").write_text(page(f"Readout {cfg.name}", body), encoding="utf-8")

    # ---- the one-page report
    lines = [f"# {cfg.name}: evaluation of {system['label']}", "",
             f"Run `{paths.root.name}` on {card['version']}, {card['questions']} questions, model {system['model']}"
             f" at {system['effort']} effort, judge {summary.get('judge_model') or 'none'}.", "",
             "| Metric | Value | 95% interval |", "|---|---|---|"]
    for k in ("reliability", "answer_correctness", "judge_correctness", "judge_faithfulness", "context_recall"):
        m = summary.get(k)
        if isinstance(m, dict) and m.get("value") is not None:
            lines.append(f"| {k.replace('_', ' ')} | {m['value']:.0%} | {m['low']:.0%} to {m['high']:.0%} |")
    lines += [f"| cost per 1,000 questions | USD {summary['cost_per_1k_questions_usd']} | |",
              f"| latency p50 / p95 | {summary['latency_p50_s']} s / {summary['latency_p95_s']} s | |", ""]
    if v:
        lines += ["Targets: " + "; ".join(f"{k} {x['verdict']}" for k, x in v.items()) + ".", ""]
    lines += [f"With {card['questions']} questions every interval is wide: treat this as a smoke test, not a release decision.",
              "", "Readout: `4-readout/index.html`. Run record: `run_record.json`."]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if progress:
        print(f"readout: {(out / 'index.html').resolve().as_uri()}")
    return dict(index=out / "index.html", details=out / "details.html", report=out / "report.md",
                charts={k: out / x for k, x in imgs.items()}, verdicts=v)
