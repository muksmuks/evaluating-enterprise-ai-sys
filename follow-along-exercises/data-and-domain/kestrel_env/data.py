"""Load the frozen Kestrelmark files, after checking them against MANIFEST.json."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]             # follow-along-exercises/
DATASET = REPO / "data-and-domain"
CORPUS = DATASET / "kestrelmark"
QUESTIONS = REPO / "ground-truth" / "questions.jsonl"
MANIFEST = REPO / "MANIFEST.json"
TODAY = "2026-12-18"                                    # the benchmark's fixed "today"


class ManifestError(RuntimeError):
    pass


def verify_manifest(root: Path = REPO) -> None:
    """Refuse to start if any frozen file differs from its recorded hash."""
    manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = []
    for rel, digest in manifest["files"].items():
        p = root / rel
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            bad.append(rel)
    if bad:
        raise ManifestError(f"{len(bad)} files differ from MANIFEST.json, e.g. {bad[:3]}")


def _csv(name: str) -> list[dict]:
    with (CORPUS / "structured" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _jsonl(rel: str) -> list[dict]:
    return [json.loads(x) for x in (CORPUS / rel).read_text(encoding="utf-8").splitlines() if x.strip()]


def _front_matter(text: str) -> tuple[dict, str]:
    """Parse the small YAML subset the pipeline writes (scalars and one list)."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta, key = {}, None
    for line in m.group(1).splitlines():
        if line.startswith("  - "):
            meta[key].append(json.loads(line[4:]))
            continue
        key, _, val = line.partition(":")
        val = val.strip()
        if val == "":
            meta[key] = []
        else:
            try:
                meta[key] = json.loads(val)
            except json.JSONDecodeError:
                meta[key] = val
    return meta, text[m.end():].strip()


@dataclass
class Dataset:
    employees: list[dict] = field(default_factory=list)
    customers: list[dict] = field(default_factory=list)
    deals: list[dict] = field(default_factory=list)
    tickets: list[dict] = field(default_factory=list)
    products: list[dict] = field(default_factory=list)
    versions: list[dict] = field(default_factory=list)
    documents: list[dict] = field(default_factory=list)   # {id, meta, text}
    meetings: list[dict] = field(default_factory=list)
    threads: list[dict] = field(default_factory=list)
    pull_requests: list[dict] = field(default_factory=list)


def load(check: bool = True) -> Dataset:
    if check:
        verify_manifest()
    ds = Dataset(employees=_csv("employees.csv"), customers=_csv("customers.csv"), deals=_csv("deals.csv"),
                 tickets=_csv("support_tickets.csv"), products=_csv("products.csv"),
                 versions=_csv("product_versions.csv"),
                 threads=_jsonl("chat/threads.jsonl"), pull_requests=_jsonl("code/pull_requests.jsonl"))
    for sub, target in (("documents", ds.documents), ("meetings", ds.meetings)):
        for p in sorted((CORPUS / sub).glob("*.md")):
            meta, body = _front_matter(p.read_text(encoding="utf-8"))
            target.append(dict(id=meta["id"], meta=meta, text=body))
    return ds


def questions(split: str | None = None) -> list[dict]:
    """The ground-truth questions, optionally only one split ("dev" or "test")."""
    qs = [json.loads(x) for x in QUESTIONS.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [q for q in qs if split is None or q["split"] == split]
