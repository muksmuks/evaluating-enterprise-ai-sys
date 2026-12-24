"""CRM, Support, Chat and Code: read-only HTTP APIs, each over its own in-memory database.

Every system owns a separate SQLite connection, so no system can join another's
tables; an agent has to combine results itself, as it would at a real company.
Every record carries an `evidence_id` in the same form the questions use.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import random
import re
import sqlite3
import threading
import time

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from .data import TODAY, Dataset


class Store:
    """A small in-memory SQLite database owned by one system."""

    def __init__(self):
        self.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.lock = threading.Lock()

    def table(self, name: str, rows: list[dict], fts: list[str] | None = None, key: str | None = None):
        cols = list(rows[0])
        self.conn.execute(f"CREATE TABLE {name} ({', '.join(c for c in cols)})")
        self.conn.executemany(f"INSERT INTO {name} VALUES ({', '.join('?' * len(cols))})",
                              [tuple(r[c] for c in cols) for r in rows])
        if fts:
            self.conn.execute(f"CREATE VIRTUAL TABLE {name}_fts USING fts5({', '.join(fts)}, {key} UNINDEXED)")
            self.conn.executemany(f"INSERT INTO {name}_fts VALUES ({', '.join('?' * (len(fts) + 1))})",
                                  [tuple(r[c] for c in fts) + (r[key],) for r in rows])
        self.conn.commit()

    def all(self, sql: str, args=()) -> list[dict]:
        with self.lock:
            return [dict(r) for r in self.conn.execute(sql, args).fetchall()]


def fts_query(q: str) -> str:
    """Turn free text into a safe FTS5 query: any of the words, best matches first."""
    words = [w for w in re.findall(r"[A-Za-z0-9]+", q) if len(w) > 1]
    return " OR ".join(f'"{w}"' for w in words) or '""'


def page(items: list[dict], limit: int, offset: int) -> dict:
    return {"total": len(items), "offset": offset, "limit": limit, "items": items[offset:offset + limit]}


def _filter(rows, **conds):
    out = rows
    for k, v in conds.items():
        if v not in (None, ""):
            out = [r for r in out if str(r.get(k, "")).lower() == str(v).lower()]
    return out


def create_app(ds: Dataset, latency_ms: int = 0, error_rate: float = 0.0, seed: int = 0, call_log: list | None = None) -> FastAPI:
    app = FastAPI(title="Kestrelmark enterprise systems", version="1.0",
                  description=f"Read-only CRM, Support, Chat and Code APIs. Today is {TODAY}.")
    rnd = random.Random(seed)
    log = call_log if call_log is not None else []

    # ------------------------------------------------------------ stores
    crm = Store()
    crm.table("customers", [dict(c, evidence_id=f"customer:{c['customer_id']}") for c in ds.customers])
    crm.table("deals", [dict(x, evidence_id=f"deal:{x['deal_id']}") for x in ds.deals])
    crm.table("products", ds.products)
    crm.table("versions", ds.versions)
    sup = Store()
    sup.table("tickets", [dict(t, evidence_id=f"ticket:{t['ticket_id']}") for t in ds.tickets],
              fts=["subject", "customer", "product"], key="ticket_id")
    chat = Store()
    msgs = [dict(m, thread_id=t["thread_id"], channel=t["channel"]) for t in ds.threads for m in t["messages"]]
    chat.table("messages", msgs, fts=["text", "author"], key="message_id")
    threads = {t["thread_id"]: t for t in ds.threads}
    code = Store()
    prs = [dict(p, ref=f"{p['repo']}#{p['number']}", reviewers=json.dumps(p["reviewers"]),
                labels=json.dumps(p["labels"])) for p in ds.pull_requests]
    code.table("pulls", [{k: v for k, v in p.items()} for p in prs], fts=["title", "body"], key="ref")
    pr_by_ref = {f"{p['repo']}#{p['number']}": p for p in ds.pull_requests}

    def pr_out(p: dict, full: bool) -> dict:
        d = {k: p[k] for k in ("repo", "number", "title", "author", "reviewers", "state", "created_at",
                               "merged_at", "labels", "ticket")}
        d["evidence_id"] = f"{p['repo']}#{p['number']}"
        if full:
            d["body"] = p["body"]
        return d

    # ------------------------------------------------------------ realism and logging
    attempts: dict[str, int] = {}

    def _fails(seed_: int, run_id: str, request_key: str) -> float:
        """A failure draw that depends only on the seed, the run, the request and the attempt number,
        so a run fails the same way whatever ran before it, and a retry gets a fresh draw."""
        key = f"{run_id}|{request_key}"
        attempts[key] = attempts.get(key, 0) + 1
        digest = hashlib.sha256(f"{seed_}|{key}|{attempts[key]}".encode()).digest()
        return int.from_bytes(digest[:8], "big") / 2 ** 64

    @app.middleware("http")
    async def realism(request: Request, call_next):
        started = time.time()
        if latency_ms:
            await asyncio.sleep(latency_ms / 1000 * (0.5 + rnd.random()))
        if error_rate and request.url.path not in ("/openapi.json", "/docs") and \
                _fails(seed, request.headers.get("x-run-id", ""), f"{request.url.path}?{request.url.query}") < error_rate:
            resp = JSONResponse({"error": "service temporarily unavailable"}, status_code=503)
        else:
            resp = await call_next(request)
        log.append(dict(run_id=request.headers.get("x-run-id", ""), system="api", path=request.url.path,
                        query=str(request.url.query), status=resp.status_code,
                        ms=round((time.time() - started) * 1000, 1)))
        return resp

    # ------------------------------------------------------------ CRM
    @app.get("/crm/customers", tags=["crm"], summary="List or find customers")
    def crm_customers(name: str = Query(None, description="Case-insensitive part of the customer name"),
                      plan: str = None, industry: str = None, region: str = None,
                      product: str = Query(None, description="Only customers using this product"),
                      limit: int = Query(20, le=100), offset: int = 0):
        rows = crm.all("SELECT * FROM customers ORDER BY customer_id")
        rows = _filter(rows, plan=plan, industry=industry, region=region)
        if name:
            rows = [r for r in rows if name.lower() in r["name"].lower()]
        if product:
            rows = [r for r in rows if product.lower() in [p.lower() for p in r["products"].split("; ")]]
        return page(rows, limit, offset)

    @app.get("/crm/customers/{customer_id}", tags=["crm"], summary="Get one customer")
    def crm_customer(customer_id: str):
        rows = crm.all("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
        if not rows:
            raise HTTPException(404, "customer not found")
        return rows[0]

    @app.get("/crm/deals", tags=["crm"], summary="List deals")
    def crm_deals(customer_id: str = None, product: str = None, stage: str = None, owner: str = None,
                  closed_from: str = Query(None, description="ISO date"), closed_to: str = Query(None, description="ISO date"),
                  limit: int = Query(20, le=100), offset: int = 0):
        rows = _filter(crm.all("SELECT * FROM deals ORDER BY close_date, deal_id"),
                       customer_id=customer_id, product=product, stage=stage, owner=owner)
        if closed_from:
            rows = [r for r in rows if r["close_date"] >= closed_from]
        if closed_to:
            rows = [r for r in rows if r["close_date"] <= closed_to]
        return page(rows, limit, offset)

    @app.get("/crm/deals/{deal_id}", tags=["crm"], summary="Get one deal")
    def crm_deal(deal_id: str):
        rows = crm.all("SELECT * FROM deals WHERE deal_id = ?", (deal_id,))
        if not rows:
            raise HTTPException(404, "deal not found")
        return rows[0]

    @app.get("/crm/products", tags=["crm"], summary="Product catalogue with releases")
    def crm_products():
        vers = crm.all("SELECT * FROM versions ORDER BY product, release_date")
        return {"items": [dict(p, releases=[v for v in vers if v["product"] == p["name"]])
                          for p in crm.all("SELECT * FROM products")]}

    # ------------------------------------------------------------ Support
    @app.get("/support/tickets", tags=["support"], summary="List tickets")
    def sup_tickets(customer_id: str = None, customer: str = None, product: str = None, severity: str = None,
                    status: str = None, assignee: str = None, opened_from: str = None, opened_to: str = None,
                    limit: int = Query(20, le=100), offset: int = 0):
        rows = _filter(sup.all("SELECT * FROM tickets ORDER BY opened, ticket_id"), customer_id=customer_id,
                       product=product, severity=severity, status=status, assignee=assignee)
        if customer:
            rows = [r for r in rows if customer.lower() in r["customer"].lower()]
        if opened_from:
            rows = [r for r in rows if r["opened"] >= opened_from]
        if opened_to:
            rows = [r for r in rows if r["opened"] <= opened_to]
        return page(rows, limit, offset)

    @app.get("/support/tickets/{ticket_id}", tags=["support"], summary="Get one ticket")
    def sup_ticket(ticket_id: str):
        rows = sup.all("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
        if not rows:
            raise HTTPException(404, "ticket not found")
        return rows[0]

    @app.get("/support/search", tags=["support"], summary="Keyword search over ticket subjects")
    def sup_search(q: str, limit: int = Query(10, le=50)):
        ids = [r["ticket_id"] for r in sup.all(
            "SELECT ticket_id FROM tickets_fts WHERE tickets_fts MATCH ? ORDER BY bm25(tickets_fts) LIMIT ?",
            (fts_query(q), limit))]
        rows = {r["ticket_id"]: r for r in sup.all("SELECT * FROM tickets")}
        return {"items": [rows[i] for i in ids]}

    # ------------------------------------------------------------ Chat
    @app.get("/chat/channels", tags=["chat"], summary="List channels")
    def chat_channels():
        counts = {}
        for t in ds.threads:
            counts[t["channel"]] = counts.get(t["channel"], 0) + 1
        return {"items": [{"name": k, "threads": v} for k, v in sorted(counts.items())]}

    @app.get("/chat/channels/{channel}/threads", tags=["chat"], summary="List a channel's threads")
    def chat_channel_threads(channel: str, date_from: str = None, date_to: str = None,
                             limit: int = Query(20, le=100), offset: int = 0):
        rows = [t for t in ds.threads if t["channel"] == channel
                and (not date_from or t["started"] >= date_from) and (not date_to or t["started"] <= date_to)]
        items = [{"thread_id": t["thread_id"], "evidence_id": t["thread_id"], "channel": t["channel"],
                  "started": t["started"], "messages": len(t["messages"]),
                  "first_message": t["messages"][0]["text"][:200]} for t in rows]
        return page(items, limit, offset)

    @app.get("/chat/threads/{thread_id}", tags=["chat"], summary="Get a whole thread")
    def chat_thread(thread_id: str):
        t = threads.get(thread_id)
        if not t:
            raise HTTPException(404, "thread not found")
        return dict(t, evidence_id=thread_id)

    @app.get("/chat/search", tags=["chat"], summary="Keyword search over messages")
    def chat_search(q: str, channel: str = None, limit: int = Query(10, le=50)):
        hits = chat.all("SELECT message_id FROM messages_fts WHERE messages_fts MATCH ? ORDER BY bm25(messages_fts) LIMIT ?",
                        (fts_query(q), 200))
        rows = {r["message_id"]: r for r in chat.all("SELECT * FROM messages")}
        out = [dict(rows[h["message_id"]], evidence_id=rows[h["message_id"]]["thread_id"]) for h in hits]
        if channel:
            out = [m for m in out if m["channel"] == channel]
        return {"items": out[:limit]}

    # ------------------------------------------------------------ Code
    @app.get("/code/repos", tags=["code"], summary="List repositories")
    def code_repos():
        counts = {}
        for p in ds.pull_requests:
            counts[p["repo"]] = counts.get(p["repo"], 0) + 1
        return {"items": [{"name": k, "pull_requests": v} for k, v in sorted(counts.items())]}

    @app.get("/code/repos/{repo}/pulls", tags=["code"], summary="List pull requests")
    def code_pulls(repo: str, state: str = None, author: str = None, label: str = None,
                   limit: int = Query(20, le=100), offset: int = 0):
        rows = [p for p in ds.pull_requests if p["repo"] == repo and (not state or p["state"] == state)
                and (not author or p["author"].lower() == author.lower()) and (not label or label in p["labels"])]
        return page([pr_out(p, False) for p in rows], limit, offset)

    @app.get("/code/repos/{repo}/pulls/{number}", tags=["code"], summary="Get one pull request")
    def code_pull(repo: str, number: int):
        p = pr_by_ref.get(f"{repo}#{number}")
        if not p:
            raise HTTPException(404, "pull request not found")
        return pr_out(p, True)

    @app.get("/code/search", tags=["code"], summary="Keyword search over pull request titles and bodies")
    def code_search(q: str, repo: str = None, limit: int = Query(10, le=50)):
        refs = [r["ref"] for r in code.all("SELECT ref FROM pulls_fts WHERE pulls_fts MATCH ? ORDER BY bm25(pulls_fts) LIMIT 200",
                                           (fts_query(q),))]
        out = [pr_out(pr_by_ref[r], False) for r in refs if not repo or pr_by_ref[r]["repo"] == repo]
        return {"items": out[:limit]}

    return app
