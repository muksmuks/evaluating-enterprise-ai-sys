"""The Kestrelmark environment: seven systems behind three access patterns.

    HR                         direct SQL access to an in-memory database
    Boxshare, Meetings             in-memory vector databases with direct access
    CRM, Support, Chat, Code   HTTP APIs over their own in-memory databases

    from kestrel_env import Environment
    env = Environment()                       # loads, checks the manifest, starts the APIs
    env.tool_specs()                          # tool definitions (JSON Schema) for any agent framework
    env.call("hr_sql", sql="SELECT name FROM employees WHERE team = 'Support'", run_id="q1")
    env.calls("q1")                           # everything that run touched, for trajectory metrics
    env.close()
"""
from __future__ import annotations

import json
import socket
import threading
import time

import httpx
import uvicorn

from .api import create_app
from .data import TODAY, load
from .hr import SCHEMA, HRDatabase
from .vectors import build_meetings, build_boxshare

STR, INT = {"type": "string"}, {"type": "integer"}


def _p(desc: str, base: dict = STR) -> dict:
    return {**base, "description": desc}


# (name, description, parameters, required, handler kind, target)
TOOLS: list[tuple] = [
    ("hr_sql", "Run one read-only SQL SELECT on the HR database. Schema:\n" + SCHEMA,
     {"sql": _p("A single SQLite SELECT statement")}, ["sql"], "hr", None),

    ("boxshare_search", "Semantic search over company documents (administration guides, release notes, design "
     "documents, policies). Returns the best-matching passages with their document ids.",
     {"query": _p("What you are looking for, in plain language"), "k": _p("Number of passages (1-20)", INT),
      "type": _p("admin_guide | release_notes | design_doc | policy"), "product": _p("Product name"),
      "version": _p("Product version, e.g. 3.2"), "status": _p("current | superseded | approved | draft")},
     ["query"], "boxshare", "search"),
    ("boxshare_get", "Fetch a whole document by id, e.g. DOC-0042.", {"doc_id": _p("Document id")}, ["doc_id"], "boxshare", "get"),
    ("boxshare_list", "List documents matching metadata filters, without text.",
     {"type": STR, "product": STR, "version": STR, "status": STR, "date_from": _p("ISO date"),
      "date_to": _p("ISO date"), "limit": INT}, [], "boxshare", "list"),

    ("meetings_search", "Semantic search over meeting transcripts (product syncs, customer reviews, incident "
     "reviews, pricing). Returns the best-matching passages with meeting ids.",
     {"query": _p("What you are looking for"), "k": _p("Number of passages (1-20)", INT),
      "type": _p("product_sync | customer_qbr | incident_review | pricing_review"), "product": STR,
      "customer": STR, "date_from": _p("ISO date"), "date_to": _p("ISO date")}, ["query"], "meetings", "search"),
    ("meetings_get", "Fetch a whole meeting transcript by id, e.g. MTG-0007.",
     {"meeting_id": _p("Meeting id")}, ["meeting_id"], "meetings", "get"),
    ("meetings_list", "List meetings matching metadata filters, without text.",
     {"type": STR, "product": STR, "customer": STR, "date_from": STR, "date_to": STR, "limit": INT}, [], "meetings", "list"),

    ("crm_list_customers", "List or find customers in the CRM.",
     {"name": _p("Part of the customer name"), "plan": _p("Starter | Growth | Enterprise"), "industry": STR,
      "region": STR, "product": _p("Only customers using this product"), "limit": INT, "offset": INT},
     [], "api", "/crm/customers"),
    ("crm_get_customer", "Get one customer by id, e.g. C017.", {"customer_id": STR}, ["customer_id"], "api", "/crm/customers/{customer_id}"),
    ("crm_list_deals", "List deals, optionally filtered.",
     {"customer_id": STR, "product": STR, "stage": _p("Prospecting | Proposal | Negotiation | Won | Lost"),
      "owner": _p("Account executive name"), "closed_from": _p("ISO date"), "closed_to": _p("ISO date"),
      "limit": INT, "offset": INT}, [], "api", "/crm/deals"),
    ("crm_get_deal", "Get one deal by id, e.g. D-0042.", {"deal_id": STR}, ["deal_id"], "api", "/crm/deals/{deal_id}"),
    ("crm_list_products", "The product catalogue, with every release and its date.", {}, [], "api", "/crm/products"),

    ("support_list_tickets", "List support tickets, optionally filtered.",
     {"customer_id": STR, "customer": _p("Part of the customer name"), "product": STR,
      "severity": _p("S1 | S2 | S3 | S4"), "status": _p("Open | Resolved"), "assignee": STR,
      "opened_from": _p("ISO date"), "opened_to": _p("ISO date"), "limit": INT, "offset": INT},
     [], "api", "/support/tickets"),
    ("support_get_ticket", "Get one ticket by id, e.g. TKT-0007.", {"ticket_id": STR}, ["ticket_id"], "api", "/support/tickets/{ticket_id}"),
    ("support_search", "Keyword search over ticket subjects.", {"q": STR, "limit": INT}, ["q"], "api", "/support/search"),

    ("chat_list_channels", "List chat channels.", {}, [], "api", "/chat/channels"),
    ("chat_list_threads", "List a channel's threads.",
     {"channel": STR, "date_from": STR, "date_to": STR, "limit": INT, "offset": INT}, ["channel"], "api",
     "/chat/channels/{channel}/threads"),
    ("chat_get_thread", "Get a whole chat thread by id, e.g. CHT-0075.", {"thread_id": STR}, ["thread_id"], "api", "/chat/threads/{thread_id}"),
    ("chat_search", "Keyword search over chat messages.", {"q": STR, "channel": STR, "limit": INT}, ["q"], "api", "/chat/search"),

    ("code_list_repos", "List code repositories.", {}, [], "api", "/code/repos"),
    ("code_list_pulls", "List a repository's pull requests.",
     {"repo": STR, "state": _p("open | merged | closed"), "author": STR, "label": STR, "limit": INT, "offset": INT},
     ["repo"], "api", "/code/repos/{repo}/pulls"),
    ("code_get_pull", "Get one pull request, with its body.", {"repo": STR, "number": INT}, ["repo", "number"], "api",
     "/code/repos/{repo}/pulls/{number}"),
    ("code_search", "Keyword search over pull request titles and bodies.", {"q": STR, "repo": STR, "limit": INT},
     ["q"], "api", "/code/search"),
]
TOOL_INDEX = {t[0]: t for t in TOOLS}


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _evidence(obj) -> list[str]:
    """Collect every evidence id in a result, in order, without repeats."""
    found = []

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("evidence_id"), str):
                found.append(x["evidence_id"])
            for k, v in x.items():
                if k == "evidence_ids" and isinstance(v, list):
                    found.extend(v)
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(obj)
    return list(dict.fromkeys(found))


class Environment:
    def __init__(self, port: int | None = None, latency_ms: int = 0, error_rate: float = 0.0, seed: int = 0,
                 check_manifest: bool = True):
        self.ds = load(check=check_manifest)
        self.options = dict(latency_ms=latency_ms, error_rate=error_rate, seed=seed)
        self.today = TODAY
        self.log: list[dict] = []
        self._api_log: list[dict] = []
        self.hr = HRDatabase(self.ds)
        self.boxshare = build_boxshare(self.ds)
        self.meetings = build_meetings(self.ds)
        self.port = port or _free_port()
        app = create_app(self.ds, latency_ms=latency_ms, error_rate=error_rate, seed=seed, call_log=self._api_log)
        self._server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=self.port, log_level="warning"))
        self._thread = threading.Thread(target=self._server.run, daemon=True)
        self._thread.start()
        while not self._server.started:
            time.sleep(0.05)
        self.base_url = f"http://127.0.0.1:{self.port}"
        self._http = httpx.Client(base_url=self.base_url, timeout=30)

    # ------------------------------------------------------------------ tools
    def tool_specs(self) -> list[dict]:
        """Tool definitions in a neutral JSON Schema form; adapt the wrapper to your agent framework."""
        return [{"name": n, "description": d,
                 "parameters": {"type": "object", "properties": props, "required": req, "additionalProperties": False}}
                for n, d, props, req, _, _ in TOOLS]

    def call(self, tool: str, run_id: str = "", **args) -> dict:
        if tool not in TOOL_INDEX:
            return {"error": f"unknown tool {tool}"}
        _, _, props, req, kind, target = TOOL_INDEX[tool]
        args = {k: v for k, v in args.items() if v not in (None, "")}
        logged = dict(args)
        missing = [r for r in req if r not in args]
        if missing:
            return {"error": f"missing arguments: {', '.join(missing)}"}
        started = time.time()
        if kind == "hr":
            result = self.hr.query(args["sql"])
        elif kind in ("boxshare", "meetings"):
            store = self.boxshare if kind == "boxshare" else self.meetings
            if target == "get":
                result = store.get(args.get("doc_id") or args.get("meeting_id"))
            else:
                result = getattr(store, target)(**args)
        else:
            path_keys = [k for k in props if "{" + k + "}" in target]
            path = target.format(**{k: args.pop(k) for k in path_keys})
            r = self._http.get(path, params=args, headers={"x-run-id": run_id})
            result = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"error": r.text}
            if r.status_code >= 400 and "error" not in result:
                result = {"error": result.get("detail", f"HTTP {r.status_code}")}
        self.log.append(dict(run_id=run_id, tool=tool, args=logged, ok="error" not in result,
                             evidence_ids=_evidence(result), ms=round((time.time() - started) * 1000, 1)))
        return result

    def calls(self, run_id: str) -> list[dict]:
        return [c for c in self.log if c["run_id"] == run_id]

    def reset_log(self) -> None:
        self.log.clear()
        self._api_log.clear()

    def close(self) -> None:
        self._http.close()
        self._server.should_exit = True
        self._thread.join(timeout=5)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def dump_tools(path) -> None:
    """Write the tool definitions to a JSON file (no servers started)."""
    specs = [{"name": n, "description": d,
              "parameters": {"type": "object", "properties": props, "required": req, "additionalProperties": False}}
             for n, d, props, req, _, _ in TOOLS]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(specs, f, indent=1)
        f.write("\n")
