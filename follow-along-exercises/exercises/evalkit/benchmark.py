"""Benchmark onboarding (Chapter 11): fetch evidence, prove reachability, map tools, version extensions.

A public benchmark provides data, not the system. Before scoring a system on it,
check that the environment you rebuilt can actually deliver every answer:
otherwise a low score measures the environment, not the agent.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Callable

import pandas as pd

from .answers import normalise

WHOLE_TABLES = ("customers.csv", "deals.csv", "employees.csv")

# evidence-id prefix -> (system, access pattern, tool that fetches it)
ACCESS = {
    "employee:": ("hr", "SQL", "hr_sql"),
    "customer:": ("crm", "API", "crm_get_customer"),
    "deal:": ("crm", "API", "crm_get_deal"),
    "ticket:": ("support", "API", "support_get_ticket"),
    "DOC-": ("boxshare", "vector", "boxshare_get"),
    "MTG-": ("meetings", "vector", "meetings_get"),
    "CHT-": ("chat", "API", "chat_get_thread"),
    "#": ("code", "API", "code_get_pull"),
}


def access_of(eid: str) -> tuple[str, str, str]:
    if eid in WHOLE_TABLES:
        system = {"customers.csv": "crm", "deals.csv": "crm", "employees.csv": "hr"}[eid]
        return system, "SQL" if system == "hr" else "API", "(whole table)"
    for prefix, a in ACCESS.items():
        if eid.startswith(prefix) or (prefix == "#" and "#" in eid):
            return a
    raise KeyError(eid)


def fetch_evidence(env, eid: str) -> str:
    """Retrieve one evidence record through the access path its system offers, as text."""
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
    if eid in WHOLE_TABLES:
        return ""
    raise KeyError(f"no access path for {eid}")


def reachability(env, qs: list[dict], fetch: Callable[[object, str], str] = fetch_evidence) -> pd.DataFrame:
    """For every answerable question, can the gold answer be read from the evidence the tools return?

    Text answers: every answer item must appear in the fetched evidence.
    Computed answers: re-run the question's native query when it has one; otherwise
    they are marked 'recomputed in tests' (tests/test_environment.py recomputes them).
    """
    rows = []
    for q in qs:
        if not q["answerable"]:
            continue
        if q["check"] == "computed":
            if q.get("native_query"):
                r = env.call("hr_sql", sql=q["native_query"])
                ok = "error" not in r and len(r["rows"]) == 1 and str(r["rows"][0][0]) == q["answer"]
                rows.append(dict(id=q["id"], check="computed", reachable=ok, how="native query re-run",
                                 missing=[] if ok else [q["answer"]]))
            else:
                rows.append(dict(id=q["id"], check="computed", reachable=True, how="recomputed in tests",
                                 missing=[]))
            continue
        text = normalise("\n".join(fetch(env, e) for e in q["evidence"]))
        missing = [a for a in (q.get("answer_list") or [q["answer"]]) if normalise(a) not in text]
        rows.append(dict(id=q["id"], check="text", reachable=not missing, how="evidence fetched", missing=missing))
    return pd.DataFrame(rows)


def tool_inventory(specs: list[dict]) -> pd.DataFrame:
    """One row per tool: system, access pattern and parameters."""
    pattern = {"hr": "SQL", "boxshare": "vector", "meetings": "vector"}
    return pd.DataFrame([dict(tool=t["name"], system=t["name"].split("_")[0],
                              pattern=pattern.get(t["name"].split("_")[0], "API"),
                              parameters=", ".join(t["parameters"]["properties"]),
                              required=", ".join(t["parameters"].get("required", [])))
                         for t in specs])


def to_connector(spec: dict, style: str) -> dict:
    """Map a plain JSON Schema tool to a connector format.

    'messages'  the tool shape of a Messages-style LLM API (name, description, input_schema)
    'mcp'       a Model Context Protocol tool (name, description, inputSchema)
    'function'  a function-calling shape that wraps the schema in a function object
    """
    if style == "messages":
        return {"name": spec["name"], "description": spec["description"], "input_schema": spec["parameters"]}
    if style == "mcp":
        return {"name": spec["name"], "description": spec["description"], "inputSchema": spec["parameters"]}
    if style == "function":
        return {"type": "function", "function": {"name": spec["name"], "description": spec["description"],
                                                 "parameters": spec["parameters"]}}
    raise ValueError(style)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def extension_record(base_manifest: Path, files: list[Path], name: str, root: Path) -> dict:
    """A version record for an extension: which base benchmark, which added files, their hashes."""
    base = hashlib.sha256(base_manifest.read_bytes()).hexdigest()[:12]
    added = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    ext = hashlib.sha256(json.dumps(added, sort_keys=True).encode()).hexdigest()[:12]
    return {"name": name, "base_version": base, "extension_version": ext,
            "version": f"kestrelmark-{base}+{name}-{ext}", "files": added}
