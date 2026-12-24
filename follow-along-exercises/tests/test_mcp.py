"""Tests for the workbench MCP server: sandboxes, the bridge, skills and the manifest."""
from __future__ import annotations

import asyncio
import json
import time

import pytest
from mcp import Client

from kestrel_env import Environment
from kestrel_mcp import Policy, Workbench


@pytest.fixture(scope="module")
def env():
    e = Environment()
    yield e
    e.close()


@pytest.fixture
def make_wb(env, tmp_path):
    made = []

    def make(**policy):
        wb = Workbench(env, skills_dir=str(tmp_path / "skills"), policy=Policy(**policy))
        made.append(wb)
        return wb
    yield make
    for wb in made:
        wb.close()


def call(wb, *steps):
    """Run (tool, arguments) steps over an in-process MCP client; return each result's JSON."""
    async def go():
        out = []
        async with Client(wb.mcp) as c:
            for name, args in steps:
                r = await c.call_tool(name, args)
                text = "".join(getattr(x, "text", "") for x in r.content)
                out.append(json.loads(text) if text[:1] in "[{" else {"is_error": r.is_error, "text": text})
        return out
    return asyncio.run(go())


def test_server_lists_its_tools_and_manifest(make_wb):
    wb = make_wb()

    async def go():
        async with Client(wb.mcp) as c:
            return [t.name for t in (await c.list_tools()).tools], await c.read_resource("kestrel://manifest")
    names, res = asyncio.run(go())
    assert {"execute", "save_skill", "list_skills", "get_manifest", "get_trace", "close_sandbox"} <= set(names)
    manifest = json.loads(res.contents[0].text)
    assert [c["system"] for c in manifest["connectors"]] == ["HR", "Boxshare", "Meetings", "CRM", "Support", "Chat", "Code"]
    assert sum(len(c["tools"]) for c in manifest["connectors"]) == 23


def test_sandbox_keeps_state_calls_through_the_bridge_and_holds_no_secrets(make_wb, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-not-a-real-key")
    wb = make_wb()
    first, = call(wb, ("execute", {"code": "r = tools.crm_get_customer(customer_id='C001')\nprint(r['name'])"}))
    assert first["error"] is None and first["tool_calls"] == 1 and first["stdout"].strip()
    sid = first["sandbox_id"]
    second, trace = call(wb, ("execute", {"sandbox_id": sid, "code": "import os\nprint(r['name'], 'ANTHROPIC_API_KEY' in os.environ)"}),
                         ("get_trace", {"sandbox_id": sid}))
    assert second["sandbox_id"] == sid and second["stdout"].split()[-1] == "False"
    assert [c["tool"] for c in trace["calls"]] == ["crm_get_customer"] and trace["calls"][0]["run_id"] == sid


def test_a_connector_argument_called_name_reaches_the_connector(make_wb):
    wb = make_wb()
    r, = call(wb, ("execute", {"code": "print(tools.crm_list_customers(name='Brightwater Energy')['items'][0]['customer_id'], "
                                        "tools.call('crm_list_customers', name='Brightwater Energy')['total'])"}))
    assert r["error"] is None and r["stdout"].split() == ["C003", "1"]


def test_sandbox_expires_after_its_ttl_and_the_bridge_refuses_it(make_wb):
    wb = make_wb(ttl_s=1.5)
    first, = call(wb, ("execute", {"code": "x = 1"}))
    token = wb.pool.sandboxes[first["sandbox_id"]].token
    time.sleep(2.6)
    assert wb.bridge.handle("/call", token, {"tool": "crm_list_products"})[0] == 403
    again, = call(wb, ("execute", {"sandbox_id": first["sandbox_id"], "code": "print('x' in globals())"}))
    assert again["sandbox_id"] != first["sandbox_id"] and "expired" in again["note"]
    assert again["stdout"].strip() == "False"


def test_runaway_code_is_stopped_and_long_output_is_cut(make_wb):
    wb = make_wb(exec_timeout_s=1, max_output_chars=100)
    stuck, long = call(wb, ("execute", {"code": "while True: pass"}), ("execute", {"code": "print('a' * 1000)"}))
    assert "stopped after" in stuck["error"] and stuck["sandbox_id"] not in wb.pool.sandboxes
    assert len(long["stdout"]) < 200 and "cut" in long["stdout"]


def test_a_saved_skill_runs_in_a_new_sandbox(make_wb):
    wb = make_wb()
    code = ("def run(customer_id):\n"
            "    return tools.crm_get_customer(customer_id=customer_id)['plan']\n")
    bad, saved, listed, used = call(
        wb, ("save_skill", {"name": "plan_of", "description": "x", "code": "print(1)"}),
        ("save_skill", {"name": "plan_of", "description": "The plan a customer is on, by customer id", "code": code}),
        ("list_skills", {}),
        ("execute", {"code": "print(skills.run('plan_of', customer_id='C001'))"}))
    assert bad["is_error"] and "run(" in bad["text"]
    assert saved["name"] == "plan_of" and [s["name"] for s in listed["skills"]] == ["plan_of"]
    assert used["error"] is None and used["stdout"].strip() and used["tool_calls"] == 1


class ScriptedHostModel:
    """A stand-in model for the MCP host: one execute, then submit. Tests the outer loop without credentials."""
    model = "scripted"

    def __init__(self):
        self.turns, self.tool_names = 0, []

    def turn(self, system, messages, tools=None):
        from kestrel_assistant.llm import ModelTurn, ToolCall
        self.turns += 1
        self.tool_names = [t["name"] for t in tools]
        if self.turns == 1:
            code = ("r = tools.hr_sql(sql=\"SELECT employee_id, office FROM employees WHERE name = 'Isla Larsen'\")\n"
                    "print(r['rows'])")
            return ModelTurn("", [ToolCall("t1", "execute", {"code": code})])
        return ModelTurn("", [ToolCall("t2", "submit_answer", {"answer": "Pune", "evidence_ids": ["employee:E003"],
                                                               "found": True})])

    assistant_message = staticmethod(lambda turn: {"role": "assistant", "content": []})
    tool_results_message = staticmethod(lambda results: {"role": "user", "content": []})


def test_the_mcp_host_returns_a_scoreable_response(make_wb):
    from kestrel_env.env import _free_port
    from kestrel_mcp.host import McpAgent
    wb = make_wb()
    model = ScriptedHostModel()
    r = McpAgent(wb.serve_in_thread(port=_free_port()), client=model).answer(
        {"id": "Q0378", "question": "Which office is Isla Larsen based in?"})
    assert model.tool_names == ["execute", "list_skills", "submit_answer"], "save_skill stays out of evaluation runs"
    assert r.error is None and r.answer == "Pune" and r.citations == ["employee:E003"]
    assert [c["tool"] for c in r.trace] == ["hr_sql"] and r.usage["executes"] == 1 and r.usage["sandboxes"] == 1
    assert not wb.pool.sandboxes, "the host closes its sandboxes when it is done"


class ScriptedDirectModel(ScriptedHostModel):
    """One direct connector call, then submit."""

    def turn(self, system, messages, tools=None):
        from kestrel_assistant.llm import ModelTurn, ToolCall
        self.turns += 1
        self.tool_names = [t["name"] for t in tools]
        if self.turns == 1:
            sql = "SELECT employee_id, office FROM employees WHERE name = 'Isla Larsen'"
            return ModelTurn("", [ToolCall("t1", "hr_sql", {"sql": sql})])
        return ModelTurn("", [ToolCall("t2", "submit_answer", {"answer": "Pune", "evidence_ids": ["employee:E003"],
                                                               "found": True})])


def test_direct_mode_traces_connector_calls_under_the_run_id():
    from kestrel_assistant import make_system
    from kestrel_env import Environment
    with Environment() as env:
        model = ScriptedDirectModel()
        agent = make_system("mcp-baseline", env, client=model)
        r = agent.answer({"id": "Q0378", "question": "Which office is Isla Larsen based in?"}, run_id="t:Q0378:0")
        assert "execute" not in model.tool_names and "hr_sql" in model.tool_names and len(model.tool_names) == 24
        assert r.error is None and r.answer == "Pune" and [c["tool"] for c in r.trace] == ["hr_sql"]
        assert r.trace[0]["run_id"].startswith("t:Q0378:0#") and r.passages[0].evidence_id == "employee:E003"
        code = make_system("mcp-current-system", env, client=ScriptedHostModel())
        assert code.url == agent.url, "one workbench per environment"
        assert code.answer({"id": "Q0378", "question": "?"}).answer == "Pune"
    assert env._workbench.pool.sandboxes == {}


def test_cheapest_model_prefers_the_newest_active_model_in_the_cheapest_line(monkeypatch):
    import datetime as dt
    import types
    from kestrel_assistant import llm

    def m(id, line, day, **kw):
        return types.SimpleNamespace(id=id, line=line, lifecycle=kw.get("lifecycle", "active"),
                                     deprecated_at=kw.get("deprecated_at"), created_at=dt.datetime(2026, 1, day))
    models = [m("opus-x", "opus", 9), m("haiku-old", "haiku", 1), m("haiku-new", "haiku", 5),
              m("haiku-dep", "haiku", 8, deprecated_at="2026-02-01"), m("sonnet-x", "sonnet", 9)]
    fake = types.SimpleNamespace(Anthropic=lambda: types.SimpleNamespace(
        models=types.SimpleNamespace(list=lambda limit: models)))
    monkeypatch.setitem(__import__("sys").modules, "anthropic", fake)
    monkeypatch.delenv("KESTREL_MODEL", raising=False)
    assert llm.cheapest_model(refresh=True) == "haiku-new"
    monkeypatch.setenv("KESTREL_MODEL", "sonnet-x")
    assert llm.cheapest_model() == "sonnet-x"
    llm._cheapest = None
    assert "USD" in llm.estimate_cost({"mcp-current-system": 5}, model="claude-haiku-4-5-20251001")


def test_without_credentials_the_cheapest_priced_model_is_chosen(monkeypatch):
    import types
    from kestrel_assistant import llm

    def no_access():
        raise RuntimeError("no credentials")
    monkeypatch.setitem(__import__("sys").modules, "anthropic", types.SimpleNamespace(Anthropic=no_access))
    monkeypatch.delenv("KESTREL_MODEL", raising=False)
    llm._cheapest = None
    assert llm.cheapest_model(refresh=True) == "claude-haiku-5-5"
    monkeypatch.setitem(llm.PRICES, "claude-haiku-6", (0.08, 0.40))       # a newer Haiku in the price table
    assert llm.cheapest_model(refresh=True) == "claude-haiku-6"
    assert llm._cheapest is None, "the fallback is not cached: a key added later is looked up live"
