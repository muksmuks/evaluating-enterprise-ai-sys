"""The evaluation harness end to end, with scripted models: every stage runs, no credentials needed."""
from __future__ import annotations

import json

import pytest

from eval_harness import ConfigError, Harness, from_dict

GOLD = {"Q0002": ("Coorg", ["CHT-0074"]), "Q0220": ("Luca Clarke is not in Pune any more.", ["employee:E036"])}


class ScriptedSystem:
    """One execute per question, then submit: the gold answer for Q0002, a denial for Q0220, a refusal else."""
    model, effort = "scripted", "medium"

    def turn(self, system, messages, tools=None):
        from kestrel_assistant.llm import ModelTurn, ToolCall
        q = messages[0]["content"]
        qid = next((i for i, t in (("Q0002", "offsite"), ("Q0220", "percentage-change")) if t in q), None)
        if len(messages) == 1:
            code = "print(tools.hr_sql(sql=\"SELECT office FROM employees WHERE employee_id = 'E036'\")['rows'])"
            return ModelTurn("", [ToolCall("t1", "execute", {"code": code})], input_tokens=1000, output_tokens=50)
        answer, ev = GOLD.get(qid, ("", []))
        return ModelTurn("", [ToolCall("t2", "submit_answer", {"answer": answer, "evidence_ids": ev,
                                                               "found": bool(answer)})], input_tokens=1200)

    assistant_message = staticmethod(lambda turn: {"role": "assistant", "content": []})
    tool_results_message = staticmethod(lambda results: {"role": "user", "content": []})


class ScriptedJudge:
    """Reads the response like a judge would, crudely: a denial ('not') fails, a bare answer passes."""
    model = "scripted-judge"

    def __init__(self):
        self.calls = 0

    def turn(self, system, messages, tools=None):
        from kestrel_assistant.llm import ModelTurn
        self.calls += 1
        prompt = messages[0]["content"]
        resp = prompt.rsplit("RESPONSE:", 1)[1]
        if "FAITHFULNESS" in prompt:
            return ModelTurn(json.dumps({"faithfulness": 40 if " not " in resp else 95, "faithfulness_reason": "x"}), [])
        good = ("Coorg" in resp) or ("REFERENCE: UNANSWERABLE" in prompt and "(no answer)" in resp)
        s = 95 if good and " not " not in resp else 5
        return ModelTurn(json.dumps({"correctness": s, "correctness_reason": "x",
                                     "completeness": s, "completeness_reason": "y"}), [])


def config(tmp_path, **over):
    raw = dict(name="t", label="scripted", output_dir=str(tmp_path),
               dataset=dict(source="kestrelmark", split="dev", ids=["Q0002", "Q0024", "Q0220"], origin="public"),
               system=dict(repeats=2), readout=dict(targets={"answer_correctness": 0.9, "latency_p95_s": 60}),
               publish=dict(leaderboard=True))
    raw.update(over)
    return from_dict(raw)


def test_every_stage_writes_its_files_and_the_readout_links_them(tmp_path):
    judge = ScriptedJudge()
    h = Harness(config(tmp_path), client=ScriptedSystem(), judge_client=judge)
    h.run()
    p = h.paths
    for f in (p.evalset, p.dataset_card, p.responses, p.system_card, p.scores, p.judgements, p.summary, p.review,
              p.readout / "index.html", p.readout / "details.html", p.readout / "report.md", p.run_record, p.history,
              p.leaderboard):
        assert f.exists() and f.stat().st_size > 0, f
    lines = [json.loads(x) for x in p.responses.read_text().splitlines()]
    assert len(lines) == 6 and {x["repeat"] for x in lines} == {0, 1}
    assert all(x["trace"] and x["trace"][0]["tool"] == "hr_sql" for x in lines), "trajectories are kept"
    assert len(list((p.readout / "traces").glob("*.html"))) == 6
    s = json.loads(p.summary.read_text())
    # the denial of Q0220 contains "Pune", so the formula counts it right: 4 of 4, and all 3 questions twice
    assert s["answer_correctness"]["value"] == 1.0 and s["answer_correctness"]["n"] == 4
    assert s["reliability"]["value"] == 1.0 and s["reliability"]["n"] == 3
    assert s["judge_agreement"]["agreement"] < 1, "the denial passes type-aware match but fails the judge"
    review = p.review.read_text()
    assert "Q0220" in review and "disagree" in review
    rec = json.loads(p.run_record.read_text())
    assert rec["verdicts"]["answer_correctness"]["verdict"] == "undecided at this n", "4 of 4 cannot show 90%"
    assert rec["system"]["tools_offered"] == ["execute", "list_skills"]
    assert "sk-ant" not in p.root.parent.joinpath("history.jsonl").read_text()


def test_stages_resume_and_reuse_what_is_already_paid_for(tmp_path):
    judge = ScriptedJudge()
    h = Harness(config(tmp_path), client=ScriptedSystem(), judge_client=judge)
    h.run()
    first = judge.calls
    h.run()                                                    # same configuration, same day: same run
    assert judge.calls == first, "unchanged answers are not judged again"
    assert len(h.paths.responses.read_text().splitlines()) == 6, "saved answers are not asked again"

    # a changed rubric is judged again; answers saved by a different version of the system refuse to resume
    lines = [json.loads(x) for x in h.paths.judgements.read_text().splitlines()]
    h.paths.judgements.write_text("".join(json.dumps(dict(j, rubric_sha="old")) + "\n" for j in lines))
    h.evaluate()
    assert judge.calls == first + len(lines), "a judgement made with another rubric is not reused"
    lines = [json.loads(x) for x in h.paths.responses.read_text().splitlines()]
    h.paths.responses.write_text("".join(json.dumps(dict(r, system_code="old")) + "\n" for r in lines[:-1]))
    with pytest.raises(RuntimeError, match="code changed"):
        h.generate()


def test_a_second_configuration_shows_progression_and_a_frontier(tmp_path):
    Harness(config(tmp_path), client=ScriptedSystem(), judge_client=ScriptedJudge()).run()
    h2 = Harness(config(tmp_path, label="low", system=dict(repeats=1, effort="low")),
                 client=ScriptedSystem(), judge_client=ScriptedJudge())
    out = h2.run()
    assert {"progression", "pareto"} <= set(out["readout"]["charts"])
    assert "What changed since" in (h2.paths.readout / "index.html").read_text()
    assert len(h2.paths.history.read_text().splitlines()) == 2


def test_the_configuration_is_validated(tmp_path):
    with pytest.raises(ConfigError, match="mcp-current-system"):
        config(tmp_path, system=dict(name="mcp-baseline"))
    with pytest.raises(ConfigError, match="unknown"):
        config(tmp_path, judge=dict(metrics=["bleu"]))
    with pytest.raises(ConfigError, match="leaderboard"):
        config(tmp_path, dataset=dict(source="kestrelmark", origin="internal"))


class SkillUser(ScriptedSystem):
    """Answers Q0109 with one call to a frozen skill, as a model that found it with list_skills would."""

    def turn(self, system, messages, tools=None):
        from kestrel_assistant.llm import ModelTurn, ToolCall
        if len(messages) == 1:
            code = ("t = skills.run('customer_team', customer='Brightwater Energy')['matches'][0]\n"
                    "print(t['customer_success_manager']['manager'], t['evidence'])")
            return ModelTurn("", [ToolCall("t1", "execute", {"code": code})], input_tokens=900, output_tokens=40)
        return ModelTurn("", [ToolCall("t2", "submit_answer", {"answer": "Mateo Rao", "found": True,
                                                               "evidence_ids": ["customer:C003", "employee:E005"]})])


def test_a_frozen_skill_store_is_hashed_recorded_and_used(tmp_path):
    import shutil
    from eval_harness.config import REPO
    store = tmp_path / "skills"
    shutil.copytree(REPO / "eval-harness" / "skills" / "examples", store)
    plain = config(tmp_path, dataset=dict(source="kestrelmark", split="dev", ids=["Q0109"], origin="public"), system=dict(repeats=1))
    explicit_none = config(tmp_path, dataset=dict(source="kestrelmark", split="dev", ids=["Q0109"], origin="public"),
                           system=dict(repeats=1, mcp=dict(skills=None)))
    with_skills = config(tmp_path, dataset=dict(source="kestrelmark", split="dev", ids=["Q0109"], origin="public"),
                         system=dict(repeats=1, mcp=dict(skills=str(store))))
    assert plain.fingerprint() == explicit_none.fingerprint(), "no skills: the run id is what it always was"
    assert with_skills.fingerprint() != plain.fingerprint(), "the skills are part of the system's version"

    h = Harness(with_skills, client=SkillUser(), judge_client=ScriptedJudge())
    h.run()
    card = json.loads(h.paths.system_card.read_text())
    assert card["skill_store"]["skills"] == ["customer_team", "office_of_fix_author"] and card["skill_store"]["sha"]
    r = json.loads(h.paths.responses.read_text().splitlines()[0])
    assert [c["tool"] for c in r["trace"]][:2] == ["crm_list_customers", "hr_sql"], "the skill's calls are traced"
    assert "2 frozen: customer_team, office_of_fix_author" in (h.paths.readout / "index.html").read_text()
    record = json.loads(h.paths.run_record.read_text())
    assert record["system"]["skill_store"]["sha"] == card["skill_store"]["sha"]
    before = with_skills.fingerprint()

    (store / "customer_team" / "SKILL.md").write_text("---\nname: customer_team\ndescription: changed\n---\n")
    edited = config(tmp_path, dataset=dict(source="kestrelmark", split="dev", ids=["Q0109"], origin="public"),
                    system=dict(repeats=1, mcp=dict(skills=str(store))))
    assert edited.fingerprint() != before, "editing a skill makes a new version"


def test_freezing_copies_the_skills_read_only(tmp_path):
    import os
    from eval_harness.config import REPO
    from eval_harness.generate import freeze_skills
    src = REPO / "eval-harness" / "skills" / "examples"
    frozen = freeze_skills(str(src), str(tmp_path))
    assert frozen["skills"] == ["customer_team", "office_of_fix_author"]
    assert not os.access(tmp_path / "customer_team" / "skill.py", os.W_OK)


def test_a_skill_store_is_validated(tmp_path):
    (tmp_path / "s" / "broken").mkdir(parents=True)
    (tmp_path / "s" / "broken" / "SKILL.md").write_text("---\nname: broken\ndescription: x\n---\n")
    (tmp_path / "s" / "broken" / "skill.py").write_text("def other():\n    pass\n")
    with pytest.raises(ConfigError, match="must define run"):
        config(tmp_path, system=dict(mcp=dict(skills=str(tmp_path / "s"))))
    with pytest.raises(ConfigError, match="no folder"):
        config(tmp_path, system=dict(mcp=dict(skills=str(tmp_path / "missing"))))
    with pytest.raises(ConfigError, match="in-process"):
        config(tmp_path, system=dict(mcp=dict(skills=str(tmp_path / "s"), server="http://127.0.0.1:1/mcp")))


# ---------------------------------------------------------------- the ground-truth format
def _gt_config(tmp_path, source, path, **dataset):
    return config(tmp_path, dataset=dict(source=source, path=str(path), split=None, origin="internal", **dataset),
                  publish=dict(leaderboard=False))


def test_the_benchmark_and_both_examples_follow_the_ground_truth_format(tmp_path):
    from eval_harness.config import REPO
    from eval_harness.prepare import load_evalset
    from eval_harness.schema import check_records, json_schema
    from kestrel_env import questions
    assert check_records([(q, q["id"]) for q in questions(None)]) == [], "all 385 Kestrelmark questions"
    gt = REPO / "eval-harness" / "ground-truth"
    assert json.loads((gt / "ground-truth.schema.json").read_text()) == json_schema(), "schema file is current"
    sets = {}
    for source in ("jsonl", "csv"):
        h = Harness(_gt_config(tmp_path / source, source, gt / f"example.{source}"))
        h.prepare()
        sets[source] = [{k: v for k, v in q.items() if k != "slices"} for q in load_evalset(h.paths)]
        card = json.loads(h.paths.dataset_card.read_text())
        assert card["format"] == "ground-truth/1" and card["questions"] == 3 and card["unanswerable"] == 1
    for a, b in zip(sets["jsonl"], sets["csv"]):
        assert {k: v for k, v in a.items() if v not in (None, [], "")} == \
               {k: v for k, v in b.items() if v not in (None, [], "")}, "a JSONL and a CSV file say the same thing"
    jsonschema = pytest.importorskip("jsonschema")
    v = jsonschema.Draft202012Validator(json_schema())
    assert list(v.iter_errors({"id": "X", "question": "q", "answerable": True, "answer_type": "entity",
                               "answer": "a", "evidence": []})), "the JSON Schema also refuses missing evidence"


def test_a_ground_truth_that_breaks_the_format_is_refused_with_every_problem(tmp_path):
    from eval_harness.prepare import DatasetError
    bad = tmp_path / "bad.jsonl"
    bad.write_text("\n".join([
        json.dumps({"id": "A1", "query": "Who?", "answerable": True, "answer_type": "entity",
                    "expected_answer": "Ann", "citations": ["X-1"]}),
        json.dumps({"id": "A2", "question": "Who?", "answerable": True, "answer_type": "entity",
                    "answer": "Ann", "evidence": []}),
        json.dumps({"id": "A3", "question": "Which?", "answerable": True, "answer_type": "list",
                    "answer": "a; b", "evidence": ["X-2"]}),
        json.dumps({"id": "A2", "question": "Phone?", "answerable": False, "answer_type": "entity",
                    "answer": "123", "evidence": []}),
        "{not json",
    ]) + "\n")
    with pytest.raises(DatasetError) as e:
        Harness(_gt_config(tmp_path, "jsonl", bad)).prepare()
    msg = str(e.value)
    assert "line 5: not valid JSON" in msg
    bad.write_text("\n".join(bad.read_text().splitlines()[:4]) + "\n")
    with pytest.raises(DatasetError) as e:
        Harness(_gt_config(tmp_path, "jsonl", bad)).prepare()
    msg = str(e.value)
    for expected in ("'query' is called 'question'", "'expected_answer' is called 'answer'",
                     "'citations' is called 'evidence'", "answerable but evidence is empty",
                     "answer_type list needs answer_list", "unanswerable question has answer_type none",
                     "has no answer", "id A2 repeats"):
        assert expected in msg, expected

    csv_bad = tmp_path / "bad.csv"
    csv_bad.write_text("id,question,answerable,answer_type,answer,evidence,hops\n"
                       "C1,Who?,maybe,entity,Ann,X-1,two\n")
    with pytest.raises(DatasetError) as e:
        Harness(_gt_config(tmp_path, "csv", csv_bad)).prepare()
    assert "answerable must be true or false" in str(e.value) and "hops must be a whole number" in str(e.value)


def test_split_and_ids_select_records_from_a_file_of_your_own(tmp_path):
    from eval_harness.prepare import DatasetError, load_evalset
    rec = dict(question="Who?", answerable=True, answer_type="entity", answer="Ann", evidence=["X-1"])
    f = tmp_path / "gt.jsonl"
    f.write_text("".join(json.dumps(dict(rec, id=f"S{i}", split=s)) + "\n" for i, s in enumerate(["dev", "test", "dev"])))
    h = Harness(_gt_config(tmp_path / "a", "jsonl", f))
    h.cfg.dataset.split = "dev"
    h.prepare()
    assert [q["id"] for q in load_evalset(h.paths)] == ["S0", "S2"]
    h = Harness(_gt_config(tmp_path / "b", "jsonl", f, ids=["S1"]))
    h.prepare()
    assert [q["id"] for q in load_evalset(h.paths)] == ["S1"]
    f.write_text(json.dumps(dict(rec, id="M1", split="dev")) + "\n" + json.dumps(dict(rec, id="M2")) + "\n")
    with pytest.raises(DatasetError, match="some records have a split"):
        Harness(_gt_config(tmp_path / "c", "jsonl", f)).prepare()
