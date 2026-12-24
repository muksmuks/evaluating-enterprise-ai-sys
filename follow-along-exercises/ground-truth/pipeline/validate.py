#!/usr/bin/env python3
"""Check the assembled corpus against the questions, then freeze it.

Checks:
  1. every evidence id exists in the corpus;
  2. every text-checked answer appears in its evidence (case-insensitive);
  3. no probe for an unanswerable question (an invented product, customer,
     person or version, or a false premise) appears anywhere in the corpus;
  4. every chat author is an employee.
Then writes MANIFEST.json (at the top of the repository) with counts and a SHA-256 per file, so
any later change to the frozen benchmark is visible.

    python3 validate.py
"""
from __future__ import annotations

import collections
import datetime as dt
import hashlib
import json
import sys

from common import BUILD, MANIFEST, OUT, QUESTIONS, REPO, load_corpus, read_csv


def main() -> int:
    corpus = load_corpus()
    low = {k: v.lower() for k, v in corpus.items()}
    everything = "\n".join(low.values())
    questions = [json.loads(line) for line in QUESTIONS.read_text(encoding="utf-8").splitlines()]
    tables = {p.name for p in (OUT / "structured").glob("*.csv")}
    errors = []
    for q in questions:
        for e in q["evidence"]:
            if e not in corpus and e not in tables:
                errors.append(f"{q['id']}: evidence {e} not in corpus")
        if q["answerable"] and q["check"] == "text":
            ev = "\n".join(low.get(e, "") for e in q["evidence"])
            for item in q["answer_list"] or [q["answer"]]:
                if item.lower() not in ev:
                    errors.append(f"{q['id']}: answer {item!r} not found in {q['evidence']}")
        if not q["answerable"]:
            for p in q.get("probes", []):
                if p.lower() in everything:
                    hits = [k for k, v in low.items() if p.lower() in v][:3]
                    errors.append(f"{q['id']}: probe {p!r} appears in {hits}")
    staff = {r["name"] for r in read_csv(OUT / "structured" / "employees.csv")}
    for line in (OUT / "chat" / "threads.jsonl").read_text(encoding="utf-8").splitlines():
        t = json.loads(line)
        for m in t["messages"]:
            if m["author"] not in staff:
                errors.append(f"{t['thread_id']}: author {m['author']!r} is not an employee")

    files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "MANIFEST.json")
    files.append(QUESTIONS)
    usage = json.loads((BUILD / "usage.json").read_text()) if (BUILD / "usage.json").exists() else {}
    by_cat = collections.Counter(q["category"] for q in questions)
    manifest = dict(
        name="Kestrelmark enterprise search benchmark", version="1.0",
        frozen=dt.date.today().isoformat(), writer_model=usage.get("model"),
        artifacts=collections.Counter(k.split("-")[0] if "#" not in k and ":" not in k else
                                      ("PR" if "#" in k else k.split(":")[0]) for k in corpus),
        questions=dict(total=len(questions), by_category=by_cat,
                       unanswerable_by_reason=collections.Counter(q.get("unanswerable_reason") for q in questions
                                                                  if not q["answerable"]),
                       by_split=collections.Counter(q["split"] for q in questions),
                       by_hops=collections.Counter(str(q["hops"]) for q in questions if q["answerable"])),
        files={p.relative_to(REPO).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")

    print(f"{len(corpus)} evidence ids, {len(questions)} questions, {len(files)} files hashed")
    print("questions by category:", dict(by_cat))
    if errors:
        print(f"{len(errors)} problems:")
        for e in errors[:60]:
            print("  ", e)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
