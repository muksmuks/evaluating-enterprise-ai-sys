"""evalkit: the evaluation code the follow-along notebooks build, chapter by chapter.

    slices          Chapter 4   cut the benchmark by need, family, source, hops
    answers         Chapter 5   exact match, token F1, type-aware correctness, refusals
    retrieval       Chapter 5   precision@k, recall@k, MRR, nDCG; context and citation recall
    judge           Chapter 5   LLM-as-a-judge rubric and parser; a statistical faithfulness stand-in
    stats           Chapter 5   standard error, bootstrap intervals, paired comparison, kappa
    agent_metrics   Chapter 6   trajectories, tool selection, pass@k and pass^k, perturbations
    groundtruth     Chapter 7   verified triple generation, complexity, anonymising, freezing
    benchmark       Chapter 11  evidence access paths, reachability, connector mapping, extension versions
    harness         Chapter 8   run a system, save the run, score it, summarise it
    report          Chapter 9   run records, side-by-side, slices, Pareto frontier
    gate            Chapter 10  regression gate and tolerances, runnable in CI
"""
from .harness import (OUTPUTS, SAMPLE, SYSTEMS_UNDER_TEST, benchmark_version, get_run, load_run, require_model,
                      run_system, score, select, summary)

__all__ = ["OUTPUTS", "SAMPLE", "SYSTEMS_UNDER_TEST", "benchmark_version", "get_run", "load_run", "require_model",
           "run_system", "score", "select", "summary"]
