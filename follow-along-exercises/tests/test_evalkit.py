"""Unit tests for the evaluation code the notebooks build. No environment needed: these run in seconds."""
from __future__ import annotations

from types import SimpleNamespace

import pandas as pd
import pytest

from evalkit.agent_metrics import pass_at_k, pass_hat_k, parameter_name_f1, perturb, invocation_accuracy
from evalkit.answers import answer_correct, exact_match, is_refusal, normalise, token_f1
from evalkit.gate import regressions, smoke_ids, tolerances_from_runs
from evalkit.groundtruth import assign_difficulty, complexity_scores
from evalkit.judge import parse_verdict
from evalkit.report import pareto_frontier
from evalkit.retrieval import ndcg_at_k, precision_at_k, recall_at_k, reciprocal_rank
from evalkit.slices import system_of
from evalkit.stats import cohen_kappa, paired_bootstrap, standard_error


def q(answer, kind="entity", answer_list=None):
    return dict(answerable=True, answer=answer, answer_type=kind, answer_list=answer_list)


def test_book_listings_give_the_printed_results():
    assert precision_at_k(["d7", "d2", "d9", "d4", "d1"], {"d2", "d4", "d8"}, 5) == 0.4
    assert round(recall_at_k(["d7", "d2", "d9", "d4", "d1"], {"d2", "d4", "d8"}, 5), 3) == 0.667
    assert round(parameter_name_f1({"table": 1, "region": 1}, {"table": 1, "region": 1, "quarter": 1}), 3) == 0.8
    assert invocation_accuracy([{"tool": "sql_query"}], [{"tool": "sql_query"}]) == 1.0
    assert round(pass_at_k(8, 6, 3), 3) == 1.0 and round(pass_hat_k(8, 6, 3), 3) == 0.357
    assert regressions({"answer_correctness": 0.82, "context_recall": 0.69},
                       {"answer_correctness": 0.81, "context_recall": 0.74}) == {"context_recall": (0.74, 0.69)}
    assert parse_verdict('{"score": 4, "reason": "ok"}')["score"] == 4
    assert parse_verdict("The answer looks good")["score"] is None


def test_normalising_dates_numbers_and_ids():
    assert normalise("3 February 2025") == "2025-02-03" == normalise("February 3, 2025")
    assert normalise("USD 2,742,000.") == "usd 2742000"
    assert normalise("DOC-0012: Design") == "doc-0012 design"
    assert "employee:e001" in normalise("see employee:E001")


def test_answer_matching_follows_the_answer_type():
    assert answer_correct("It shipped on 2025-02-03.", q("3 February 2025", "date"))
    assert answer_correct("The total is 2742000 dollars", q("USD 2,742,000", "number"))
    assert not answer_correct("The total is 2742", q("USD 2,742,000", "number"))
    assert answer_correct("Coorg, in Karnataka", q("Coorg"))
    assert not answer_correct("Coorgshire", q("Coorg"))
    assert answer_correct("DuckDB, Parquet and CSV", q("x", "list", ["DuckDB", "Parquet"]))
    assert not answer_correct("DuckDB only", q("x", "list", ["DuckDB", "Parquet"]))
    assert exact_match(" paris ", "Paris") and round(token_f1("the cat sat", "cat sat down"), 3) == 0.667


def test_refusals_are_recognised():
    assert is_refusal("I could not find this in the available sources.")
    assert is_refusal(SimpleNamespace(abstained=True, answer="anything"))
    assert not is_refusal("Pune")


def test_retrieval_ranking_metrics():
    assert reciprocal_rank(["a", "b", "c"], {"c"}) == pytest.approx(1 / 3)
    assert ndcg_at_k(["x", "a"], {"a"}, 2) < ndcg_at_k(["a", "x"], {"a"}, 2) == 1.0


def test_statistics():
    assert round(standard_error(0.8, 200), 3) == 0.028
    assert round(cohen_kappa([1, 1, 0, 0], [1, 0, 0, 0]), 2) == 0.5
    r = paired_bootstrap([0, 0, 1, 1, 0, 0], [1, 1, 1, 1, 0, 1])
    assert r["mean_difference"] > 0 and r["changed"] == 3


def test_tolerances_and_smoke_tier():
    tol = tolerances_from_runs([{"answer_correctness": x} for x in (0.80, 0.82, 0.79, 0.81, 0.83)],
                               metrics=["answer_correctness"])
    assert 0.02 < tol["answer_correctness"] < 0.04
    ids = smoke_ids()
    assert len(ids) == 20 and ids == smoke_ids()


def test_pareto_frontier_uses_all_three_measures():
    pts = pd.DataFrame(dict(reliability=[0.8, 0.7, 0.8], cost=[2, 1, 3], latency=[1, 1, 0.5]))
    assert list(pareto_frontier(pts)) == [True, True, True]
    pts.loc[2, "latency"] = 2
    assert list(pareto_frontier(pts)) == [True, True, False]


def test_slices_and_complexity():
    assert [system_of(e) for e in ["DOC-0001", "lumen-query#3", "employee:E001", "deals.csv"]] == \
        ["boxshare", "code", "hr", "crm"]
    qs = [dict(question="w " * n, evidence=["employees.csv"] if n > 20 else ["DOC-0001"], check="text",
               hops=1, scores=None) for n in range(5, 30, 5)]
    for x in qs:
        x["scores"] = complexity_scores(x)
    ranked = assign_difficulty(qs)
    assert [x["difficulty"] for x in ranked].count("challenging") == 0 or ranked[-1]["difficulty"] == "challenging"


def test_perturbations_keep_names_and_ids():
    text = "Which office is Isla Larsen based in, for ticket TKT-0007?"
    for kind in ("typos", "case", "filler", "synonyms"):
        assert perturb(text, kind) != "" and perturb(text, kind) == perturb(text, kind)
    assert "Isla Larsen" in perturb(text, "typos") and "TKT-0007" in perturb(text, "typos")


def test_the_sample_tier_is_the_notebooks_five_questions():
    from evalkit import SAMPLE
    from evalkit.gate import TIERS, tier_questions
    assert TIERS[0] == "sample" and tier_questions("sample") == ("dev", SAMPLE) and len(SAMPLE) == 5
    from kestrel_env import questions
    dev = {q["id"]: q for q in questions("dev")}
    assert all(i in dev for i in SAMPLE) and any(not dev[i]["answerable"] for i in SAMPLE)
