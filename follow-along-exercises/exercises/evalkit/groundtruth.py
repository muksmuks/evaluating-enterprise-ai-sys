"""Ground truth (Chapter 7): generate verified triples, grade complexity, anonymise, freeze.

The asymmetry the chapter relies on: writing a correct SQL query and running it is
easier and more reliable than reading documents and inventing correct answers. So
generation starts from the structured knowledge layer (here, the HR database):

    write a native query -> verify it -> execute it -> phrase it as a question

`generate_triples` is the book's listing. It takes the "writer" as a function, so
the same code runs with a language model or, as here by default, with a template
writer that needs no model.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
from pathlib import Path


# ------------------------------------------------------------------ the book's listing
def generate_triples(llm, verify, execute, schema, seeds, n, complexity, max_attempts=200):
    """Produce <nl_query, native_query, answer> triples from a knowledge layer."""
    triples, attempts = [], 0
    while len(triples) < n and attempts < max_attempts:
        attempts += 1
        native = llm(f"Schema:\n{schema}\nExamples:\n{seeds}\n"
                     f"Write one new {complexity} query.")
        if not verify(native):          # a query that does not run, or reads nothing, is discarded
            continue
        answer = execute(native)        # the answer comes from the database, never from the writer
        if answer is None:
            continue
        nl_query = llm(f"Rewrite this query as a question a business "
                       f"user would ask:\n{native}")
        triples.append({"nl_query": nl_query,
                        "native_query": native,
                        "answer": answer})
    return triples


# ------------------------------------------------------------------ a writer that needs no model
TEMPLATES = {
    "simple": [
        ("SELECT office FROM employees WHERE name = '{name}'", "Which office is {name} based in?"),
        ("SELECT title FROM employees WHERE name = '{name}'", "What is {name}'s job title?"),
        ("SELECT count(*) FROM employees WHERE team = '{team}'", "How many people work in the {team} team?"),
    ],
    "moderate": [
        ("SELECT m.name FROM employees e JOIN employees m ON m.employee_id = e.manager_id WHERE e.name = '{name}'",
         "Who is {name}'s manager?"),
        ("SELECT count(*) FROM employees WHERE team = '{team}' AND office = '{office}'",
         "How many people in the {team} team are based in {office}?"),
        ("SELECT name FROM employees WHERE team = '{team}' ORDER BY start_date LIMIT 1",
         "Who has been in the {team} team the longest?"),
    ],
    "challenging": [
        ("SELECT count(*) FROM employees WHERE manager_id = (SELECT employee_id FROM employees WHERE name = '{name}')",
         "How many people report directly to {name}?"),
        ("SELECT m.name FROM employees e JOIN employees m ON m.employee_id = e.manager_id "
         "JOIN employees g ON g.employee_id = m.manager_id WHERE e.name = '{name}'",
         "Who is the manager of {name}'s manager?"),
        ("SELECT office FROM employees WHERE team = '{team}' GROUP BY office ORDER BY count(*) DESC, office LIMIT 1",
         "Which office has the most people in the {team} team?"),
    ],
}


class TemplateWriter:
    """Stands in for a language model in `generate_triples`: fills query templates with real values.

    Called with the "write a query" prompt it returns SQL; called with the "rewrite" prompt it returns
    the matching question. A real model would write more varied queries and phrasings; the
    verification and execution steps stay exactly the same.
    """

    def __init__(self, employees: list[dict], seed: int = 0):
        self.rng = random.Random(seed)
        self.values = dict(name=sorted({e["name"] for e in employees}), team=sorted({e["team"] for e in employees}),
                           office=sorted({e["office"] for e in employees}))
        self.phrasing: dict[str, str] = {}

    def __call__(self, prompt: str) -> str:
        if prompt.startswith("Rewrite"):
            return self.phrasing.get(prompt.split("\n", 1)[1], "")
        level = re.search(r"Write one new (\w+) query", prompt).group(1)
        sql, question = self.rng.choice(TEMPLATES[level])
        slots = {k: self.rng.choice(v) for k, v in self.values.items()}
        native = sql.format(**slots)
        self.phrasing[native] = question.format(**slots)
        return native


def sql_verifier(env):
    """Accept a query only if it is one read-only SELECT that runs and returns exactly one value."""
    def verify(native: str) -> bool:
        if not native.strip().lower().startswith("select") or ";" in native.strip().rstrip(";"):
            return False
        r = env.call("hr_sql", sql=native, run_id="__groundtruth__")
        return "error" not in r and len(r.get("rows", [])) == 1 and len(r["rows"][0]) == 1 \
            and r["rows"][0][0] not in (None, "", 0)
    return verify


def sql_executor(env):
    def execute(native: str):
        r = env.call("hr_sql", sql=native, run_id="__groundtruth__")
        return None if "error" in r or not r.get("rows") else str(r["rows"][0][0])
    return execute


# ------------------------------------------------------------------ complexity (book listing)
DIMENSIONS = ["understanding", "retrieved_size", "aggregation", "correlation"]


def complexity_scores(q: dict) -> dict:
    """Score a Kestrelmark question 0-3 on each dimension, from what the ground truth records."""
    n_words = len(q["question"].split())
    whole_table = any(e.endswith(".csv") for e in q["evidence"])
    systems = {e.split(":")[0].split("-")[0].split("#")[0] for e in q["evidence"]}
    return dict(understanding=min(3, n_words // 8),
                retrieved_size=3 if whole_table else min(3, len(q["evidence"])),
                aggregation=3 if q["check"] == "computed" else 0,
                correlation=min(3, max(0, q["hops"] - 1) + max(0, len(systems) - 1)))


def assign_difficulty(queries, split=(0.3, 0.6, 0.1)):
    """Rank queries by total complexity score and cut into three buckets."""
    ranked = sorted(queries,
                    key=lambda q: sum(q["scores"][d] for d in DIMENSIONS))
    n = len(ranked)
    simple_end = round(n * split[0])
    moderate_end = simple_end + round(n * split[1])
    for i, q in enumerate(ranked):
        q["difficulty"] = ("simple" if i < simple_end
                           else "moderate" if i < moderate_end
                           else "challenging")
    return ranked


# ------------------------------------------------------------------ anonymising (book listing)
FAKE_NAMES = ["John Doe", "Jane Roe", "Alex Smith", "Sam Lee"]


def anonymise(rows, person_cols, category_cols, numeric_cols, seed=42):
    """Replace names with fake names, shuffle categories, add numeric noise."""
    rng = random.Random(seed)
    name_map = {}
    out = [dict(r) for r in rows]
    for col in person_cols:
        for r in out:
            name = r[col]
            if name not in name_map:
                name_map[name] = FAKE_NAMES[len(name_map) % len(FAKE_NAMES)]
            r[col] = name_map[name]
    for col in category_cols:
        values = sorted({r[col] for r in out})
        shuffled = values[:]
        rng.shuffle(shuffled)
        mapping = dict(zip(values, shuffled))
        for r in out:
            r[col] = mapping[r[col]]
    for col in numeric_cols:
        for r in out:
            r[col] = round(r[col] * rng.uniform(0.9, 1.1), 2)
    return out


def pseudonym_map(names, seed: int = 42) -> dict[str, str]:
    """One distinct, stable pseudonym per real name (unlike the book's four-name toy list)."""
    first = ["Ada", "Ben", "Cleo", "Dev", "Esme", "Finn", "Gia", "Hugo", "Iris", "Jude", "Kai", "Lena", "Milo",
             "Nora", "Omar", "Pia", "Quinn", "Ravi", "Sara", "Theo"]
    last = ["Ash", "Birch", "Cedar", "Dale", "Elm", "Fern", "Glen", "Hale", "Ivy", "Juniper", "Knoll", "Larch",
            "Moss", "Nash", "Oak", "Pine", "Reed", "Sorrel", "Thorn", "Vale"]
    pool = [f"{a} {b}" for a in first for b in last]
    random.Random(seed).shuffle(pool)
    return {n: pool[i] for i, n in enumerate(sorted(set(names)))}


# ------------------------------------------------------------------ freezing
def hash_files(paths, root: Path) -> dict[str, str]:
    return {Path(p).relative_to(root).as_posix(): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}


def changed_files(manifest: dict, root: Path) -> list[str]:
    """Files whose content no longer matches the manifest (missing files count as changed)."""
    bad = []
    for rel, digest in manifest["files"].items():
        p = root / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            bad.append(rel)
    return bad


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
