"""Stage 5, publish: make the run part of the record.

Output
  run_record.json              the run's identity card: configuration, fingerprints, dataset and system cards,
                               headline scores with intervals, the verdict against targets, and where every file is
  <use case>/history.jsonl     one line per published run of the use case: the history store
  leaderboard.md               public datasets only: one row per published run, for comparison with others

Why: the history store is what makes the scores useful beyond today. Progression charts, comparisons with
earlier runs, CI baselines, and later the optimisation and prediction of maturity levels 3 and 4, all read it.
Results on internal data stay internal; only a public dataset's results can go on a leaderboard.
"""
from __future__ import annotations

import json
import time

from .config import RunConfig, RunPaths


def headline(summary: dict) -> dict:
    """The flat numbers of a summary: an interval's value, or the number itself."""
    return {k: (v.get("value") if isinstance(v, dict) and "value" in v else v) for k, v in summary.items()
            if not isinstance(v, dict) or "value" in v}


def run_label(cfg: RunConfig, system_card: dict) -> str:
    return cfg.label or f"{system_card.get('effort', '')} effort ×{cfg.system.repeats}".strip()


def build_record(cfg: RunConfig, paths: RunPaths, verdicts: dict | None = None) -> dict:
    card = json.loads(paths.dataset_card.read_text())
    system = json.loads(paths.system_card.read_text())
    summary = json.loads(paths.summary.read_text())
    rel = lambda p: str(p.relative_to(paths.use_case))
    return dict(
        run_id=paths.root.name, use_case=cfg.name, label=run_label(cfg, system), description=cfg.description,
        config_fingerprint=cfg.fingerprint(), config=cfg.to_dict(), dataset=card, system=system,
        judge=dict(model=summary.get("judge_model"), effort=cfg.judge.effort, metrics=cfg.judge.metrics,
                   pass_score=cfg.judge.pass_score),
        headline=headline(summary), summary=summary, verdicts=verdicts or {},
        evaluation_cost_usd=dict(system=summary.get("system_usd"), judge=summary.get("judge_usd")),
        files=dict(evalset=rel(paths.evalset), responses=rel(paths.responses), scores=rel(paths.scores),
                   judgements=rel(paths.judgements), readout=rel(paths.readout / "index.html")),
        published_at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def load_history(paths: RunPaths) -> list[dict]:
    if not paths.history.exists():
        return []
    return [json.loads(x) for x in paths.history.read_text(encoding="utf-8").splitlines() if x.strip()]


def publish(cfg: RunConfig, paths: RunPaths, verdicts: dict | None = None, progress: bool = True) -> dict:
    record = build_record(cfg, paths, verdicts)
    paths.run_record.write_text(json.dumps(record, indent=1, default=str), encoding="utf-8")
    paths.config_copy.write_text(json.dumps(cfg.to_dict(), indent=1), encoding="utf-8")
    if cfg.publish.history:
        others = [r for r in load_history(paths) if r["run_id"] != record["run_id"]]   # republishing replaces
        paths.history.write_text("".join(json.dumps(r, default=str) + "\n" for r in others + [record]),
                                 encoding="utf-8")
    if cfg.publish.leaderboard:
        write_leaderboard(paths)
    if progress:
        print(f"publish: run record {paths.run_record.relative_to(paths.use_case.parent)}"
              + (f"; history of {cfg.name} now holds {len(load_history(paths))} run(s)" if cfg.publish.history else "")
              + ("; leaderboard updated" if cfg.publish.leaderboard else ""))
    return record


def write_leaderboard(paths: RunPaths) -> None:
    """Every published run on a public dataset, across use cases, best reliability first."""
    rows = []
    for hist in sorted(paths.use_case.parent.glob("*/history.jsonl")):
        for x in hist.read_text(encoding="utf-8").splitlines():
            r = json.loads(x)
            if r["dataset"].get("origin") == "public":
                h = r["headline"]
                rows.append((h.get("reliability") or 0, f"| {r['dataset']['version']} | {r['system']['system']} "
                             f"({r['label']}) | {r['system']['model']} | {h.get('reliability', 0):.0%} | "
                             f"{(h.get('judge_correctness') or 0):.0%} | {h.get('cost_per_1k_questions_usd')} | "
                             f"{h.get('latency_p50_s')} | {h.get('questions')} | {r['published_at'][:10]} |"))
    head = ("# Leaderboard\n\nPublished runs on public datasets. Few questions mean wide intervals: read the "
            "run records before ranking.\n\n| Benchmark | System | Model | Reliability | Judge correctness | "
            "USD per 1k | p50 s | Questions | Date |\n|---|---|---|---|---|---|---|---|---|\n")
    paths.leaderboard.write_text(head + "\n".join(t for _, t in sorted(rows, key=lambda x: -x[0])) + "\n",
                                 encoding="utf-8")
