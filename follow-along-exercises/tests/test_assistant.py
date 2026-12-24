"""Tests for the systems under evaluation: the search assistant and the agent loop."""
from __future__ import annotations

import pytest

from kestrel_assistant import NOT_FOUND, ToolAgent, make_system
from kestrel_assistant.llm import ModelTurn, ToolCall
from kestrel_env import Environment, questions


@pytest.fixture(scope="module")
def env():
    e = Environment()
    yield e
    e.close()


def test_every_version_answers_with_traceable_evidence(env):
    q = next(x for x in questions("dev") if x["id"] == "Q0124")    # "Which plan is Ironwood Academy on?"
    for version in ("search-v1", "search-v2", "search-v3"):
        r = make_system(version, env).answer(q, run_id=f"test-{version}")
        assert r.trace, "every answer must leave tool calls in the log"
        assert set(r.citations) <= {e for c in r.trace for e in c["evidence_ids"]}, "cite only what was seen"
        assert 0 <= r.confidence <= 1
    assert "Starter" in make_system("search-v3", env).answer(q, run_id="t-v3b").answer


def test_the_search_assistant_is_deterministic(env):
    q = questions("dev")[0]
    a = make_system("search-v2", env).answer(q, run_id="det-a")
    b = make_system("search-v2", env).answer(q, run_id="det-b")
    assert (a.answer, a.citations) == (b.answer, b.citations)


def test_low_confidence_means_declining(env):
    r = make_system("search-v1", env, abstain_below=1.01).answer("Anything at all?", run_id="decline")
    assert r.abstained and r.answer == NOT_FOUND and r.citations == []


class ScriptedClient:
    """A stand-in model: calls one tool, then submits. Tests the agent loop without credentials."""
    model = "scripted"

    def __init__(self):
        self.turns = 0

    def turn(self, system, messages, tools=None):
        self.turns += 1
        if self.turns == 1:
            return ModelTurn("", [ToolCall("t1", "hr_sql", {"sql": "SELECT employee_id, office FROM employees "
                                                                   "WHERE name = 'Isla Larsen'"})])
        return ModelTurn("", [ToolCall("t2", "submit_answer", {"answer": "Pune", "evidence_ids": ["employee:E003"],
                                                               "found": True})])

    @staticmethod
    def assistant_message(turn):
        return {"role": "assistant", "content": []}

    @staticmethod
    def tool_results_message(results):
        return {"role": "user", "content": [r[1] for r in results]}


def test_agent_loop_with_a_scripted_model(env):
    agent = ToolAgent(env, client=ScriptedClient())
    r = agent.answer({"id": "Q0378", "question": "Which office is Isla Larsen based in?"}, run_id="agent-test")
    assert r.answer == "Pune" and r.citations == ["employee:E003"] and not r.abstained
    assert [c["tool"] for c in r.trace] == ["hr_sql"] and r.usage["turns"] == 2
    assert r.passages and "Pune" in r.passages[0].text


def test_ensure_model_skips_cleanly_without_credentials(monkeypatch, capsys):
    """No credentials and no way to ask (a batch run): no model, no crash, and nothing leaks into os.environ."""
    import getpass
    import os
    from kestrel_assistant import ensure_model
    for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "KESTREL_USE_MODEL", "KESTREL_NO_PROMPT"):
        monkeypatch.delenv(var, raising=False)

    def no_stdin(prompt=""):
        raise RuntimeError("no input available")
    monkeypatch.setattr(getpass, "getpass", no_stdin)
    assert ensure_model() is False
    assert "MODEL-SETUP.md" in capsys.readouterr().out and "ANTHROPIC_API_KEY" not in os.environ
