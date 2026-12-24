"""Tests for the Kestrelmark environment (data-and-domain/kestrel_env).

    pytest -q tests

The key test proves that every answerable question can be answered through the
environment's own access paths: SQL for HR, the vector databases for Boxshare and
Meetings, and the APIs for CRM, Support, Chat and Code.
"""
from __future__ import annotations

import json

import pytest

from kestrel_env import Environment, questions

QUESTIONS = questions()


@pytest.fixture(scope="session")
def env():
    e = Environment()
    yield e
    e.close()


def fetch(env: Environment, eid: str) -> str:
    """Retrieve one evidence id through the access path its system offers."""
    if eid.startswith("employee:"):
        r = env.call("hr_sql", sql=f"SELECT * FROM employees WHERE employee_id = '{eid.split(':')[1]}'")
        return json.dumps(dict(zip(r["columns"], r["rows"][0])))
    if eid.startswith("customer:"):
        return json.dumps(env.call("crm_get_customer", customer_id=eid.split(":")[1]))
    if eid.startswith("deal:"):
        return json.dumps(env.call("crm_get_deal", deal_id=eid.split(":")[1]))
    if eid.startswith("ticket:"):
        return json.dumps(env.call("support_get_ticket", ticket_id=eid.split(":")[1]))
    if eid.startswith("DOC-"):
        r = env.call("boxshare_get", doc_id=eid)
        return json.dumps(r["metadata"]) + "\n" + r["text"]
    if eid.startswith("MTG-"):
        r = env.call("meetings_get", meeting_id=eid)
        return json.dumps(r["metadata"]) + "\n" + r["text"]
    if eid.startswith("CHT-"):
        return json.dumps(env.call("chat_get_thread", thread_id=eid), ensure_ascii=False)
    if "#" in eid:
        repo, n = eid.split("#")
        return json.dumps(env.call("code_get_pull", repo=repo, number=int(n)), ensure_ascii=False)
    if eid in ("customers.csv", "deals.csv", "employees.csv"):
        return ""  # whole-table answers are checked in test_whole_tables
    raise AssertionError(f"no access path for {eid}")


def test_hr_is_read_only(env):
    assert "error" in env.call("hr_sql", sql="DELETE FROM employees")
    assert "error" in env.call("hr_sql", sql="CREATE TABLE x (a)")
    assert env.call("hr_sql", sql="SELECT count(*) AS n FROM employees")["rows"] == [[65]]


def test_every_answer_is_reachable(env):
    failures = []
    for q in QUESTIONS:
        if not q["answerable"] or q["check"] != "text":
            continue
        text = "\n".join(fetch(env, e) for e in q["evidence"]).lower()
        for item in q["answer_list"] or [q["answer"]]:
            if item.lower() not in text:
                failures.append((q["id"], item))
    assert not failures, failures[:10]


def _all_pages(env, tool, **args):
    items, offset = [], 0
    while True:
        r = env.call(tool, limit=100, offset=offset, **args)
        items += r["items"]
        offset += 100
        if offset >= r["total"]:
            return items


def test_whole_tables(env):
    customers = _all_pages(env, "crm_list_customers")
    deals = _all_pages(env, "crm_list_deals")
    assert len(customers) == 40 and len(deals) == 102
    by_id = {c["customer_id"]: c for c in customers}
    # recompute every computed answer from what the tools return
    won = lambda y: [x for x in deals if x["stage"] == "Won" and x["close_date"][:4] == y]
    unchecked = []
    for q in [q for q in QUESTIONS if q["answerable"] and q["check"] == "computed"]:
        text = q["question"]
        y = text.rstrip("?")[-4:]
        if text.startswith("How many people work in"):
            team = text[len("How many people work in "):].rstrip("?")
            assert str(env.call("hr_sql", sql=f"SELECT count(*) FROM employees WHERE team = '{team}'")["rows"][0][0]) == q["answer"]
        elif text.endswith("customers are on the Enterprise plan?"):
            ind = text[len("Which "):].split(" customers")[0]
            names = sorted(c["name"] for c in customers if c["industry"].lower() == ind and c["plan"] == "Enterprise")
            assert names == q["answer_list"], q["id"]
        elif text.startswith("What was the total value of won"):
            prod = text.split("won ")[1].split(" deals")[0]
            assert f"USD {sum(int(x['amount_usd']) for x in won(y) if x['product'] == prod):,}" == q["answer"], q["id"]
        elif " deals were won in " in text:
            prod = text[len("How many "):].split(" deals")[0]
            assert str(sum(x["product"] == prod for x in won(y))) == q["answer"], q["id"]
        elif text.startswith("Which account executive won the most"):
            tot = {}
            for x in won(y):
                tot[x["owner"]] = tot.get(x["owner"], 0) + int(x["amount_usd"])
            assert max(tot, key=tot.get) == q["answer"], q["id"]
        elif text.startswith("How many deals were won with customers in"):
            reg = text.split("customers in ")[1].rsplit(" in ", 1)[0]
            assert str(sum(by_id[x["customer_id"]]["region"] == reg for x in won(y))) == q["answer"], q["id"]
        elif text.startswith("How many customers in"):
            reg = text.split(" in ", 1)[1].split(" are on")[0]
            assert str(sum(c["region"] == reg and c["plan"] == "Growth" for c in customers)) == q["answer"]
        elif text.startswith("What is") and "annual recurring revenue" in text:
            name = text[len("What is "):].split("'s annual")[0]
            c = next(c for c in customers if c["name"] == name)
            assert f"USD {int(c['arr_usd']):,}" == q["answer"]
        elif "total value of deals won with" in text:
            ind = text.split("won with ")[1].split(" customers")[0]
            total = sum(int(x["amount_usd"]) for x in deals if x["stage"] == "Won" and x["close_date"][:4] == y
                        and by_id[x["customer_id"]]["industry"].lower() == ind)
            assert f"USD {total:,}" == q["answer"], q["id"]
        elif text.startswith("How many engineers on the"):
            prod = text.split("on the ")[1].split(" team")[0]
            office = text.rstrip("?").split("based in ")[1]
            r = env.call("hr_sql", sql=f"SELECT count(*) FROM employees WHERE team = '{prod}' AND office = '{office}' "
                                       "AND title LIKE '%Engineer%' AND title <> 'Engineering Manager'")
            assert str(r["rows"][0][0]) == q["answer"], q["id"]
        else:
            unchecked.append(q["id"])
    assert not unchecked, f"computed questions with no check: {unchecked}"


def test_semantic_search_finds_documents(env):
    """A baseline, not a target: how often plain semantic search finds the evidence in its top 5."""
    hits = total = 0
    for q in QUESTIONS:
        for e in q["evidence"]:
            if e.startswith(("DOC-", "MTG-")):
                tool = "boxshare_search" if e.startswith("DOC-") else "meetings_search"
                found = {h["evidence_id"] for h in env.call(tool, query=q["question"], k=5)["hits"]}
                hits += e in found
                total += 1
    recall = hits / total
    print(f"\nbaseline recall@5 for Boxshare and meeting evidence: {recall:.0%} of {total}")
    assert recall > 0.5


def test_multi_source_chain(env):
    """Answer one multi-source question by chaining systems: chat -> CRM."""
    q = next(q for q in QUESTIONS if q["question"].startswith("Who is the customer success manager for the customer that reported"))
    bug = q["question"].split(" issue where ", 1)[1].rstrip("?")
    threads = [m["evidence_id"] for m in env.call("chat_search", q=bug, channel="support-escalations", limit=10)["items"]]
    assert q["evidence"][0] in threads, "keyword search should surface the escalation thread"
    thread = env.call("chat_get_thread", thread_id=q["evidence"][0])
    text = " ".join(m["text"] for m in thread["messages"])
    names = [c["name"] for c in _all_pages(env, "crm_list_customers") if c["name"] in text]
    assert len(names) == 1
    cust = env.call("crm_list_customers", name=names[0])["items"][0]
    assert cust["customer_success_manager"] == q["answer"]


def test_call_log_records_evidence(env):
    env.call("crm_get_customer", customer_id="C001", run_id="log-test")
    env.call("boxshare_search", query="security policy", k=3, run_id="log-test")
    calls = env.calls("log-test")
    assert [c["tool"] for c in calls] == ["crm_get_customer", "boxshare_search"]
    assert calls[0]["evidence_ids"] == ["customer:C001"] and calls[0]["args"] == {"customer_id": "C001"}
    assert all(e.startswith("DOC-") for e in calls[1]["evidence_ids"])


def test_environments_coexist(env):
    """A second environment in the same process must not break the first, even after it closes."""
    before = env.call("boxshare_search", query="release notes", k=3)["hits"]
    with Environment(error_rate=0.5, seed=3) as other:
        other.call("meetings_search", query="product sync", k=2)
    after = env.call("boxshare_search", query="release notes", k=3)["hits"]
    assert [r["evidence_id"] for r in before] == [r["evidence_id"] for r in after]
