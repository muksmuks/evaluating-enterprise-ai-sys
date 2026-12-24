"""Shared paths and helpers for the Kestrelmark dataset pipeline."""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]             # follow-along-exercises/
OUT = REPO / "data-and-domain" / "kestrelmark"          # the corpus
BUILD = REPO / "ground-truth" / "build"                 # plan, draft cache and generation log
PLAN = BUILD / "plan.json"
QUESTIONS = REPO / "ground-truth" / "questions.jsonl"   # the ground truth
MANIFEST = REPO / "MANIFEST.json"                       # SHA-256 of every frozen file

COMPANY = "Kestrelmark"
DOMAIN = "kestrelmark.example"                          # reserved TLD: never a real address


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def row_text(row: dict) -> str:
    return "; ".join(f"{k}: {v}" for k, v in row.items())


def load_corpus() -> dict[str, str]:
    """Map every evidence id to the text a retriever could see for it.

    Ids: DOC-0001 (document), MTG-0001 (meeting), CHT-0001 (chat thread),
    lumen-query#12 (pull request), and structured rows such as
    employee:E001, customer:C001, ticket:TKT-0001, deal:D-0001.
    """
    corpus: dict[str, str] = {}
    struct = OUT / "structured"
    for fname, prefix, key in [
        ("employees.csv", "employee", "employee_id"),
        ("customers.csv", "customer", "customer_id"),
        ("support_tickets.csv", "ticket", "ticket_id"),
        ("deals.csv", "deal", "deal_id"),
        ("products.csv", "product", "product_id"),
        ("product_versions.csv", "version", "version_id"),
    ]:
        p = struct / fname
        if p.exists():
            for r in read_csv(p):
                corpus[f"{prefix}:{r[key]}"] = row_text(r)
    for sub, pre in [("documents", "DOC-"), ("meetings", "MTG-")]:
        for p in sorted((OUT / sub).glob(f"{pre}*.md")):
            corpus[p.name.split("_")[0]] = p.read_text(encoding="utf-8")
    chat = OUT / "chat" / "threads.jsonl"
    if chat.exists():
        for line in chat.read_text(encoding="utf-8").splitlines():
            t = json.loads(line)
            corpus[t["thread_id"]] = f"#{t['channel']}\n" + "\n".join(
                f"[{m['ts']}] {m['author']}: {m['text']}" for m in t["messages"])
    prs = OUT / "code" / "pull_requests.jsonl"
    if prs.exists():
        for line in prs.read_text(encoding="utf-8").splitlines():
            pr = json.loads(line)
            corpus[f"{pr['repo']}#{pr['number']}"] = pr_text(pr)
    return corpus


def pr_text(pr: dict) -> str:
    return (f"{pr['repo']}#{pr['number']}: {pr['title']}\n"
            f"Author: {pr['author']}\nReviewers: {', '.join(pr['reviewers']) or 'none'}\n"
            f"State: {pr['state']}; created {pr['created_at']}; merged {pr['merged_at'] or '-'}\n"
            f"Ticket: {pr['ticket'] or '-'}\n\n{pr['body']}")
