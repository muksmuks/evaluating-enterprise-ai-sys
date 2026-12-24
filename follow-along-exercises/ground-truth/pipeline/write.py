#!/usr/bin/env python3
"""Write the Kestrelmark text artifacts with a language model, then assemble the corpus.

Reads build/plan.json (from plan.py). For each artifact it asks the model to
write realistic text from the brief, and checks that every `must_include`
string appears word for word; drafts that miss one are retried with feedback.
Drafts are cached in build/drafts/, so an interrupted run resumes where it
stopped and a finished artifact is never paid for twice.

    export ANTHROPIC_API_KEY=...        # or sign in with `ant auth login`
    python3 write.py                    # generate missing drafts, then assemble
    python3 write.py --assemble-only    # rebuild the corpus from cached drafts
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from common import BUILD, COMPANY, OUT, PLAN, QUESTIONS

MODEL = "claude-haiku-5-5"
PRICE_IN, PRICE_OUT = 0.10, 0.50          # USD per million tokens (prompts under 100K)
DRAFTS = BUILD / "drafts"
MAX_ATTEMPTS = 4

SYSTEM = """You write realistic internal records for {company}, an invented software company, for an \
evaluation dataset. {brief}

Rules:
- British English. Plain, specific, professional; the way real colleagues write.
- Everything is fictional. Never mention real companies, real people, real customers or real commercial products. \
Open-source technologies (PostgreSQL, DuckDB, Apache Iceberg and similar) may be named.
- Use only the people named in the request. Do not invent other employees or customers.
- Do not invent version numbers, prices, dates, ticket ids, pull request numbers or setting values beyond those \
given. Do not give any other value for a setting that the request specifies.
- No feature is ever removed, withdrawn or rolled back, and nobody leaves the company; never suggest otherwise.
- Every string listed under REQUIRED must appear exactly as written (same words, spelling and capitalisation)."""

KIND_RULES = {
    "document": "Write the document in Markdown, starting with a level-1 heading that is its title. "
                "Return only the document.",
    "meeting": "Write a meeting transcript in Markdown. Start with a level-1 heading (the meeting title) and a "
               "line giving the date. Then speaker turns, one per paragraph, as '**Full Name:** text'. "
               "Use only the attendees listed. Return only the transcript.",
    "chat": "Write a workplace chat conversation as JSON. Messages are short and informal, like a real team chat. "
            "Each message has an author (one of the people listed) and its text.",
    "pr": "Write a pull request for a code-hosting site as JSON.",
}


def schema_for(a: dict) -> dict | None:
    if a["kind"] == "chat":
        return {"type": "object", "additionalProperties": False, "required": ["messages"],
                "properties": {"messages": {"type": "array", "items": {
                    "type": "object", "additionalProperties": False, "required": ["author", "text"],
                    "properties": {"author": {"type": "string", "enum": a["people"]},
                                   "text": {"type": "string"}}}}}}
    if a["kind"] == "pr":
        props = {"body": {"type": "string"}}
        if a.get("needs_title"):
            props = {"title": {"type": "string"}, **props}
        return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}
    return None


def prompt_for(a: dict, missing: list[str] | None) -> str:
    parts = [KIND_RULES[a["kind"]], "", f"TITLE: {a['title']}" if a["title"] else "",
             f"DATE: {a['date']}", f"LENGTH: {a['length']}", "", f"BRIEF: {a['brief']}"]
    if a["people"]:
        parts += ["", "PEOPLE: " + "; ".join(a["people"])]
    if a["meta"].get("attendees"):
        parts += ["", "ATTENDEES: " + "; ".join(a["meta"]["attendees"])]
    if a["must_include"]:
        parts += ["", "REQUIRED (each must appear exactly as written):"] + [f"- {m}" for m in a["must_include"]]
    if missing:
        parts += ["", "Your previous draft left out these required strings. Include each one exactly as written: "
                  + " | ".join(missing)]
    return "\n".join(p for p in parts if p is not None)


def draft_text(a: dict, out: dict) -> str:
    if a["kind"] == "chat":
        return "\n".join(m["text"] for m in out["messages"])
    if a["kind"] == "pr":
        return out.get("title", "") + "\n" + out["body"]
    return out["text"]


def problems(a: dict, out: dict, forbidden: list[str]) -> list[str]:
    text = draft_text(a, out).lower()
    missing = [m for m in a["must_include"] if m.lower() not in text]
    bad = [f for f in forbidden if f.lower() in text]
    if bad:
        missing.append("(and do not mention: " + ", ".join(bad) + ")")
    if a["kind"] == "chat" and len(out["messages"]) < 3:
        missing.append("(write at least 3 messages)")
    return missing


usage = {"input": 0, "output": 0, "calls": 0}
lock = threading.Lock()


def generate(client, system: str, a: dict, forbidden: list[str]) -> tuple[str, bool]:
    missing = None
    best = None
    for attempt in range(MAX_ATTEMPTS):
        cfg = {"effort": "low"}
        sch = schema_for(a)
        if sch:
            cfg["format"] = {"type": "json_schema", "schema": sch}
        r = client.messages.create(model=MODEL, max_tokens=6000, system=system,
                                   messages=[{"role": "user", "content": prompt_for(a, missing)}],
                                   extra_body={"output_config": cfg})
        with lock:
            usage["input"] += r.usage.input_tokens
            usage["output"] += r.usage.output_tokens
            usage["calls"] += 1
        if r.stop_reason != "end_turn":
            missing = [f"(the previous reply stopped early: {r.stop_reason}; keep within the length)"]
            continue
        text = "".join(b.text for b in r.content if b.type == "text").strip()
        try:
            out = json.loads(text) if sch else {"text": text}
        except json.JSONDecodeError:
            missing = ["(reply with valid JSON only)"]
            continue
        missing = problems(a, out, forbidden)
        best = out
        if not missing:
            out["attempts"] = attempt + 1
            (DRAFTS / f"{safe(a['id'])}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
            return a["id"], True
    if best is not None:  # keep the closest draft for inspection; it is not used
        (DRAFTS / f"{safe(a['id'])}.failed.json").write_text(
            json.dumps({**best, "missing": missing}, ensure_ascii=False, indent=1), encoding="utf-8")
    return a["id"], False


def safe(aid: str) -> str:
    return aid.replace("#", "__")


def front_matter(a: dict) -> str:
    lines = ["---", f"id: {a['id']}", f"title: {json.dumps(a['title'], ensure_ascii=False)}", f"date: {a['date']}"]
    for k, v in a["meta"].items():
        if k == "attendees":
            lines.append("attendees:")
            lines += [f"  - {json.dumps(x, ensure_ascii=False)}" for x in v]
        else:
            lines.append(f"{k}: {json.dumps(v, ensure_ascii=False) if isinstance(v, str) else v}")
    return "\n".join(lines + ["---", ""])


def assemble(plan: dict) -> None:
    for sub in ("documents", "meetings", "chat", "code"):
        d = OUT / sub
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*"):
            f.unlink()
    drafts = {}
    for a in plan["artifacts"]:
        p = DRAFTS / f"{safe(a['id'])}.json"
        if p.exists():
            drafts[a["id"]] = json.loads(p.read_text(encoding="utf-8"))
    threads, missing = [], []
    for a in plan["artifacts"]:
        out = drafts.get(a["id"])
        if out is None:
            missing.append(a["id"])
            continue
        if a["kind"] in ("document", "meeting"):
            (OUT / a["path"]).write_text(front_matter(a) + out["text"].strip() + "\n", encoding="utf-8")
        elif a["kind"] == "chat":
            # spread messages over the thread's days, inside office hours (UTC), in order
            start = dt.date.fromisoformat(a["date"])
            span = (dt.date.fromisoformat(a["meta"]["end"]) - start).days
            n = len(out["messages"])
            msgs, prev_day, minute = [], None, 0
            for i, m in enumerate(out["messages"]):
                day = start + dt.timedelta(days=span * i // max(1, n - 1))
                minute = minute + 7 + (i * 13) % 29 if day == prev_day else 4 * 60 + (i * 37) % 90
                prev_day = day
                ts = dt.datetime.combine(day, dt.time()) + dt.timedelta(minutes=min(minute, 13 * 60))
                msgs.append(dict(message_id=f"{a['id']}-{i + 1:02d}", ts=ts.strftime("%Y-%m-%dT%H:%M:00Z"),
                                 author=m["author"], text=m["text"]))
            threads.append(dict(thread_id=a["id"], channel=a["meta"]["channel"], started=a["date"], messages=msgs))
    (OUT / "chat" / "threads.jsonl").write_text(
        "".join(json.dumps(t, ensure_ascii=False) + "\n" for t in threads), encoding="utf-8")
    prs = []
    for pr in plan["pull_requests"]:
        ref = f"{pr['repo']}#{pr['number']}"
        out = drafts.get(ref)
        if out is None:
            continue
        prs.append(dict(pr, title=pr["title"] or out.get("title", ""), body=out["body"]))
    (OUT / "code" / "pull_requests.jsonl").write_text(
        "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in prs), encoding="utf-8")
    repos = sorted({p["repo"] for p in plan["pull_requests"]})
    (OUT / "code" / "repos.json").write_text(json.dumps(
        [dict(name=r, pull_requests=sum(1 for p in prs if p["repo"] == r)) for r in repos], indent=1) + "\n",
        encoding="utf-8")
    print(f"assembled: {len(plan['artifacts']) - len(missing)} artifacts; missing drafts: {len(missing)}")
    if missing:
        print("  missing:", ", ".join(missing[:20]), "..." if len(missing) > 20 else "")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="generate at most N artifacts (for a trial run)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    DRAFTS.mkdir(parents=True, exist_ok=True)
    if not args.assemble_only:
        import anthropic
        client = anthropic.Anthropic(max_retries=6)
        system = SYSTEM.format(company=COMPANY, brief=plan["company_brief"])
        # strings that must never appear: the probes behind the unanswerable questions
        forbidden = sorted({p for line in QUESTIONS.read_text(encoding="utf-8").splitlines()
                            for p in json.loads(line).get("probes", [])
                            if json.loads(line).get("unanswerable_reason") == "nonexistent_entity"})
        # filler pull requests must not duplicate the planted bug fixes, or "which PR fixed X?" turns ambiguous
        planted = {}
        for pr in plan["pull_requests"]:
            if pr["title"]:
                planted.setdefault(pr["repo"], []).append(pr["title"])
        for a in plan["artifacts"]:
            if a.get("needs_title"):
                repo = a["id"].split("#")[0]
                if planted.get(repo):
                    a["brief"] += " Do not work on any of these, which are fixed elsewhere: " + "; ".join(planted[repo]) + "."
        todo = [a for a in plan["artifacts"] if not (DRAFTS / f"{safe(a['id'])}.json").exists()]
        if args.limit:
            todo = todo[:args.limit]
        print(f"{len(todo)} artifacts to write with {MODEL}")
        failed = []
        with ThreadPoolExecutor(args.workers) as pool:
            futs = [pool.submit(generate, client, system, a, forbidden) for a in todo]
            for i, f in enumerate(as_completed(futs), start=1):
                aid, ok = f.result()
                if not ok:
                    failed.append(aid)
                if i % 25 == 0 or i == len(futs):
                    cost = usage["input"] / 1e6 * PRICE_IN + usage["output"] / 1e6 * PRICE_OUT
                    print(f"  {i}/{len(futs)} done, {len(failed)} failed, {usage['calls']} calls, ~USD {cost:.2f}",
                          flush=True)
        log = BUILD / "usage.json"
        prev = json.loads(log.read_text()) if log.exists() else {"input": 0, "output": 0, "calls": 0}
        log.write_text(json.dumps({k: prev[k] + usage[k] for k in usage} | {"model": MODEL}, indent=1) + "\n")
        if failed:
            print("failed after retries (rerun to try again):", ", ".join(failed))
    assemble(plan)


if __name__ == "__main__":
    sys.exit(main())
