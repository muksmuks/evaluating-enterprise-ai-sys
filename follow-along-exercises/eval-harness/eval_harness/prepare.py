"""Stage 1, prepare: turn the ground truth into the evaluation set this run will ask, and freeze it.

Output
  1-evalset/evalset.jsonl       one question per line: id, question, gold answer, gold evidence, slices
  1-evalset/dataset_card.json   what the set is: source, origin, version, size, slice counts, and its hash

Why: every later stage reads this file, not the benchmark, so a run can always show exactly what it asked.
The hash in the card lets two runs prove they asked the same questions before anyone compares their scores.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from .config import RunConfig, RunPaths

from .schema import FIELDS, LIST_FIELDS, SCHEMA_VERSION, check_records


class DatasetError(ValueError):
    """The ground truth cannot be used: it does not follow the ground-truth format (schema.py)."""


def _raise(errs: list[str], source: str) -> None:
    if errs:
        raise DatasetError(f"{source} does not follow the ground-truth format ({SCHEMA_VERSION}):\n  "
                           + "\n  ".join(errs))


def _select(cfg: RunConfig, records: list[tuple[dict, str]], source: str) -> list[dict]:
    """Check every record, then keep the configured split and ids."""
    _raise(check_records(records), source)
    qs = [q for q, _ in records]
    has_split = [("split" in q) for q in qs]
    if any(has_split) and not all(has_split):
        _raise(["some records have a split and others do not: give every record one, or none"], source)
    split = cfg.dataset.split
    if all(has_split):
        qs = [q for q in qs if not split or q["split"] == split]
    else:
        qs = [dict(q, split=split or "all") for q in qs]
    if cfg.dataset.ids:
        wanted = list(dict.fromkeys(cfg.dataset.ids))
        by_id = {q["id"]: q for q in qs}
        missing = [i for i in wanted if i not in by_id]
        if missing:
            raise DatasetError(f"not in the {split or 'whole'} split of {source}: {missing}")
        qs = [by_id[i] for i in wanted]
    if not qs:
        raise DatasetError(f"no questions in the {split} split of {source}")
    return qs


def _path(cfg: RunConfig) -> Path:
    path = Path(cfg.dataset.path)
    if not path.is_absolute() and cfg.source_file:
        path = Path(cfg.source_file).parent / path
    if not path.is_file():
        raise DatasetError(f"no ground-truth file at {path}")
    return path


def _from_kestrelmark(cfg: RunConfig) -> tuple[list[dict], str]:
    from kestrel_env import questions
    from evalkit.harness import benchmark_version
    records = [(q, f"kestrelmark {q.get('id')}") for q in questions(None)]
    return _select(cfg, records, "the Kestrelmark benchmark"), f"kestrelmark-1.0@{benchmark_version()}"


def _from_jsonl(cfg: RunConfig) -> tuple[list[dict], str]:
    """A ground-truth file of your own, one record per line in the ground-truth format."""
    path = _path(cfg)
    records, errs = [], []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append((json.loads(line), f"{path.name} line {n}"))
        except json.JSONDecodeError as e:
            errs.append(f"{path.name} line {n}: not valid JSON ({e.msg})")
    _raise(errs, path.name)
    return _select(cfg, records, path.name), f"{path.stem}@{hashlib.sha256(path.read_bytes()).hexdigest()[:12]}"


def _cell(name: str, raw: str, where: str, errs: list[str]):
    """One CSV cell as the format's type: lists are separated by ';', an empty cell is empty."""
    kind = FIELDS[name][0]
    v = raw.strip()
    if name in LIST_FIELDS:
        return [x.strip() for x in v.split(";") if x.strip()]
    if not v:
        return None if name in ("answer", "answer_list", "hops", "check") else v
    if kind == "bool":
        if v.lower() in ("true", "1", "yes"):
            return True
        if v.lower() in ("false", "0", "no"):
            return False
        errs.append(f"{where}: {name} must be true or false, not {v!r}")
        return v
    if kind == "int":
        try:
            return int(v)
        except ValueError:
            errs.append(f"{where}: {name} must be a whole number, not {v!r}")
            return v
    return v


def _from_csv(cfg: RunConfig) -> tuple[list[dict], str]:
    """A ground-truth file of your own: one row per question, one column per field of the format.
    List fields (evidence, answer_list, tags, probes) separate their items with ';'."""
    path = _path(cfg)
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = [c.strip() for c in (reader.fieldnames or []) if c]
        records, errs = [], []
        for n, row in enumerate(reader, 2):
            where = f"{path.name} line {n}"
            q = {}
            for k, v in row.items():
                if not k:
                    continue
                k = k.strip()
                if k in FIELDS:
                    q[k] = _cell(k, v or "", where, errs)
                else:
                    q[k] = v                      # left for the format check to name
            records.append((q, where))
    if not columns:
        errs.append(f"{path.name}: no header row")
    _raise(errs, path.name)
    return _select(cfg, records, path.name), f"{path.stem}@{hashlib.sha256(path.read_bytes()).hexdigest()[:12]}"


LOADERS = {"kestrelmark": _from_kestrelmark, "jsonl": _from_jsonl, "csv": _from_csv}


def _slices(q: dict) -> dict:
    try:
        from evalkit.slices import question_slices
        return question_slices(q)
    except Exception:  # noqa: BLE001 - a question of your own may lack the fields the Kestrelmark slices read
        return dict(category=q.get("category"), answer_type=q.get("answer_type"), hops=q.get("hops"),
                    answerable=q["answerable"], split=q.get("split"))


def prepare(cfg: RunConfig, paths: RunPaths) -> dict:
    qs, version = LOADERS[cfg.dataset.source](cfg)
    rows = [dict(q, slices=_slices(q)) for q in qs]
    text = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
    paths.evalset.write_text(text, encoding="utf-8")
    card = dict(
        use_case=cfg.name, source=cfg.dataset.source, origin=cfg.dataset.origin, version=version,
        format=SCHEMA_VERSION,
        split=cfg.dataset.split, questions=len(rows), answerable=sum(q["answerable"] for q in rows),
        unanswerable=sum(not q["answerable"] for q in rows),
        by_category=dict(Counter(r["slices"].get("category") for r in rows)),
        by_answer_type=dict(Counter(r["slices"].get("answer_type") for r in rows)),
        by_hops=dict(Counter(str(r["slices"].get("hops")) for r in rows)),
        evalset_sha256=hashlib.sha256(text.encode()).hexdigest()[:16])
    paths.dataset_card.write_text(json.dumps(card, indent=1), encoding="utf-8")
    return card


def load_evalset(paths: RunPaths) -> list[dict]:
    if not paths.evalset.exists():
        raise FileNotFoundError("no evaluation set: run the prepare stage first")
    return [json.loads(x) for x in paths.evalset.read_text(encoding="utf-8").splitlines() if x.strip()]
