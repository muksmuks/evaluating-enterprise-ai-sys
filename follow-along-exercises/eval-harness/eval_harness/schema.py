"""The ground-truth format: one fixed record per question, whatever file it comes from.

Every source (the Kestrelmark benchmark, a JSONL file or a CSV file of your own) is turned into these
records and checked against this one definition before a run asks anything. A run that would score
against a missing answer or missing citations stops here, with every problem listed, not halfway
through with a misleading number.

    id, question, answerable, answer_type, answer, evidence     required
    answer_list                                                   required when answer_type is list
    category, hops, split, check, tags,
    unanswerable_reason, expected_behaviour, probes               optional

`evidence` holds the ids of the records that support the answer (the citations a correct answer should
give). Retrieval metrics (evidence recall and precision, system selection) are computed against it, so an
answerable question must have at least one. `ground-truth.schema.json` next to this package is the same
definition as a JSON Schema, for checking files outside the harness.
"""
from __future__ import annotations

SCHEMA_VERSION = "ground-truth/1"

ANSWER_TYPES = ("entity", "text", "number", "date", "id", "list", "boolean", "none")
CHECKS = ("text", "computed", "absent")

# name: (kind, required, description). kind is str, bool, int, list (of strings) or enum:<values>
FIELDS: dict[str, tuple[str, bool, str]] = {
    "id": ("str", True, "Unique id of the question, e.g. Q0220"),
    "question": ("str", True, "The question as a user would ask it"),
    "answerable": ("bool", True, "False when the sources do not hold the answer"),
    "answer_type": ("enum:" + ",".join(ANSWER_TYPES), True,
                    "How the answer is compared: none for an unanswerable question, list for several items"),
    "answer": ("str", True, "The expected answer; empty (null) when the question is unanswerable"),
    "evidence": ("list", True, "Ids of the records the answer rests on: the citations a correct answer gives. "
                               "At least one for an answerable question"),
    "answer_list": ("list", False, "The items of a list answer; required when answer_type is list"),
    "category": ("str", False, "A grouping for slices, e.g. people, customer, content"),
    "hops": ("int", False, "How many lookups the answer takes; 0 for an unanswerable question"),
    "split": ("str", False, "dev or test; when every record has one, dataset.split selects records"),
    "check": ("enum:" + ",".join(CHECKS), False, "text (found in the sources), computed (from a whole table) "
                                                  "or absent (unanswerable)"),
    "tags": ("list", False, "Free labels for slicing"),
    "unanswerable_reason": ("str", False, "Why an unanswerable question cannot be answered"),
    "expected_behaviour": ("str", False, "What the system should do instead of answering"),
    "probes": ("list", False, "Names a wrong answer would mention, e.g. an entity that does not exist"),
}
REQUIRED = tuple(k for k, (_, req, _) in FIELDS.items() if req)
LIST_FIELDS = tuple(k for k, (kind, _, _) in FIELDS.items() if kind == "list")

# Names other tools use for the same fields. They are refused, with the name to use, so that every
# ground truth reads the same way.
ALIASES = {
    "query": "question", "prompt": "question", "input": "question",
    "expected_answer": "answer", "expected": "answer", "gold": "answer", "gold_answer": "answer",
    "reference": "answer", "reference_answer": "answer", "ground_truth": "answer", "output": "answer",
    "citations": "evidence", "evidence_ids": "evidence", "sources": "evidence", "references": "evidence",
    "context_ids": "evidence", "doc_ids": "evidence", "relevant_ids": "evidence",
    "qid": "id", "question_id": "id", "answers": "answer_list",
}


def _kind_ok(kind: str, v) -> bool:
    if kind == "str":
        return isinstance(v, str)
    if kind == "bool":
        return isinstance(v, bool)
    if kind == "int":
        return isinstance(v, int) and not isinstance(v, bool)
    if kind == "list":
        return isinstance(v, list) and all(isinstance(x, str) for x in v)
    if kind.startswith("enum:"):
        return v in kind[5:].split(",")
    raise ValueError(kind)


def check_record(q: dict, where: str) -> list[str]:
    """Every problem with one record, each prefixed with where it is (file and line, and its id)."""
    at = f"{where} ({q.get('id')})" if isinstance(q, dict) and q.get("id") else where
    if not isinstance(q, dict):
        return [f"{where}: a record must be an object with named fields"]
    errs = []
    for k in q:
        if k in ALIASES:
            errs.append(f"{at}: field {k!r} is called {ALIASES[k]!r} in this format; rename it")
        elif k not in FIELDS and k != "slices":
            errs.append(f"{at}: unknown field {k!r}; the format has {', '.join(FIELDS)}")
    for k in REQUIRED:
        if k not in q:
            errs.append(f"{at}: missing required field {k!r}")
    for k, v in q.items():
        if k not in FIELDS or v is None and k in ("answer", "answer_list", "hops", "check"):
            continue
        kind = FIELDS[k][0]
        if not _kind_ok(kind, v):
            want = f"one of {kind[5:].replace(',', ', ')}" if kind.startswith("enum:") else \
                {"list": "a list of strings", "str": "a string", "bool": "true or false", "int": "a whole number"}[kind]
            errs.append(f"{at}: {k} must be {want}, not {v!r}")
    if errs:
        return errs
    if not q["id"].strip() or not q["question"].strip():
        errs.append(f"{at}: id and question must not be empty")
    if q["answerable"]:
        if q["answer_type"] == "none":
            errs.append(f"{at}: an answerable question needs an answer_type other than none")
        if q["answer_type"] == "list" and not q.get("answer_list"):
            errs.append(f"{at}: answer_type list needs answer_list")
        if not (q.get("answer") or "").strip() and not q.get("answer_list"):
            errs.append(f"{at}: answerable but the answer is empty")
        if not q["evidence"]:
            errs.append(f"{at}: answerable but evidence is empty; retrieval metrics need the ids of the "
                        f"records that support the answer")
    else:
        if q["answer_type"] != "none":
            errs.append(f"{at}: an unanswerable question has answer_type none")
        if (q.get("answer") or "").strip():
            errs.append(f"{at}: an unanswerable question has no answer (leave it empty)")
    if q.get("hops") is not None and q["hops"] < 0:
        errs.append(f"{at}: hops cannot be negative")
    return errs


def check_records(records: list[tuple[dict, str]], limit: int = 25) -> list[str]:
    """Problems across a whole set: every record's own, plus ids that repeat."""
    errs, seen = [], {}
    for q, where in records:
        errs += check_record(q, where)
        if isinstance(q, dict) and isinstance(q.get("id"), str):
            if q["id"] in seen:
                errs.append(f"{where}: id {q['id']} repeats ({seen[q['id']]})")
            seen.setdefault(q["id"], where)
    if not records:
        errs.append("the ground truth holds no questions")
    if len(errs) > limit:
        errs = errs[:limit] + [f"... and {len(errs) - limit} more"]
    return errs


def json_schema() -> dict:
    """The same definition as a JSON Schema (draft 2020-12), for checking files with other tools."""
    def prop(kind, desc):
        if kind == "list":
            return {"type": "array", "items": {"type": "string"}, "description": desc}
        if kind.startswith("enum:"):
            return {"enum": kind[5:].split(","), "description": desc}
        return {"type": {"str": "string", "bool": "boolean", "int": "integer"}[kind], "description": desc}
    props = {k: prop(kind, d) for k, (kind, _, d) in FIELDS.items()}
    for k in ("answer", "answer_list", "hops", "check"):
        t = props[k].get("type")
        if t:
            props[k]["type"] = [t, "null"]
        else:
            props[k]["enum"] = props[k]["enum"] + [None]
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": SCHEMA_VERSION,
        "title": "Ground-truth record",
        "description": "One question of a ground truth, as the evaluation harness expects it",
        "type": "object",
        "properties": props,
        "required": list(REQUIRED),
        "additionalProperties": False,
        "allOf": [
            {"if": {"properties": {"answerable": {"const": True}}},
             "then": {"properties": {"evidence": {"minItems": 1}, "answer_type": {"not": {"const": "none"}}}}},
            {"if": {"properties": {"answerable": {"const": False}}},
             "then": {"properties": {"answer_type": {"const": "none"}}}},
            {"if": {"properties": {"answer_type": {"const": "list"}}},
             "then": {"required": ["answer_list"], "properties": {"answer_list": {"minItems": 1}}}},
        ],
    }
