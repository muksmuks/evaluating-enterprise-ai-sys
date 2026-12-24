"""A minimal evaluation harness for the system under evaluation (Chapter 8).

Five stages, each writing files the next one reads:

    prepare    the evaluation set, validated and frozen            1-evalset/
    generate   the system's answers and trajectories                2-responses/
    evaluate   statistical metrics and LLM-judge scores             3-scores/
    readout    summary, drill-down, traces, charts, report          4-readout/
    publish    run record, history store, leaderboard               run_record.json, history.jsonl

    from eval_harness import Harness
    h = Harness("eval-harness/configs/kestrelmark-sample.yaml")
    h.run()                     # or h.prepare(), h.generate(), ... one stage at a time
"""
from .config import ConfigError, RunConfig, RunPaths, from_dict, load
from .pipeline import STAGES, Harness, estimate

__all__ = ["ConfigError", "Harness", "RunConfig", "RunPaths", "STAGES", "estimate", "from_dict", "load"]
