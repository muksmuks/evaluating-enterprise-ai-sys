"""Boxshare and Meetings: in-memory vector databases with direct access.

Each system is its own Chroma collection in an ephemeral (in-memory) client.
Callers search by meaning, filter on metadata, or fetch a whole record by id.
Embeddings use Chroma's default local model (all-MiniLM-L6-v2, ONNX).
"""
from __future__ import annotations

import re
import threading

import chromadb
from chromadb.config import Settings

from .data import Dataset

CHUNK_CHARS = 1200
_client = None
_client_lock = threading.Lock()


def _shared_client():
    global _client
    with _client_lock:
        if _client is None:
            _client = chromadb.EphemeralClient(settings=Settings(anonymized_telemetry=False))
        return _client


def _ymd(date: str) -> int:
    return int(date.replace("-", ""))


def _pack(parts: list[str], limit: int) -> list[str]:
    chunks, cur = [], ""
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if cur and len(cur) + len(part) + 2 > limit:
            chunks.append(cur)
            cur = part
        else:
            cur = f"{cur}\n\n{part}" if cur else part
    if cur:
        chunks.append(cur)
    return chunks


def chunk_document(text: str) -> list[str]:
    """Split on level-2 headings, then pack paragraphs up to CHUNK_CHARS."""
    sections = re.split(r"\n(?=## )", text)
    out = []
    for s in sections:
        out += _pack(s.split("\n\n"), CHUNK_CHARS) if len(s) > CHUNK_CHARS else [s.strip()]
    return [c for c in out if c]


def chunk_meeting(text: str) -> list[str]:
    """Pack consecutive speaker turns up to CHUNK_CHARS."""
    return _pack(text.split("\n\n"), CHUNK_CHARS)


class VectorStore:
    """One system's vector database. Records are chunked; ids stay record-level."""

    def __init__(self, name: str, records: list[dict], meta_fn, chunker, id_label: str):
        self.records = {r["id"]: r for r in records}
        self.meta_fn, self.id_label = meta_fn, id_label
        ids, docs, metas = [], [], []
        for r in records:
            meta = meta_fn(r)
            for i, chunk in enumerate(chunker(r["text"])):
                ids.append(f"{r['id']}::{i}")
                docs.append(f"{r['meta']['title']}\n\n{chunk}")
                metas.append({**meta, "chunk": i})
        self.n_chunks = len(ids)
        client = _shared_client()
        with _client_lock:
            # Environments in one process share the collection: the data is frozen, so it is identical.
            # Rebuild only if it is missing or incomplete; never delete one another environment is using.
            self.col = client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
            if self.col.count() != len(ids):
                client.delete_collection(name)
                self.col = client.create_collection(name, metadata={"hnsw:space": "cosine"})
                for start in range(0, len(ids), 256):
                    self.col.add(ids=ids[start:start + 256], documents=docs[start:start + 256],
                                 metadatas=metas[start:start + 256])

    @staticmethod
    def _where(filters: dict) -> dict | None:
        conds = []
        for k, v in filters.items():
            if v in (None, ""):
                continue
            if k == "date_from":
                conds.append({"date_ymd": {"$gte": _ymd(v)}})
            elif k == "date_to":
                conds.append({"date_ymd": {"$lte": _ymd(v)}})
            else:
                conds.append({k: v})
        if not conds:
            return None
        return conds[0] if len(conds) == 1 else {"$and": conds}

    def search(self, query: str, k: int = 5, **filters) -> dict:
        k = max(1, min(int(k), 20))
        res = self.col.query(query_texts=[query], n_results=k, where=self._where(filters))
        hits = []
        for cid, doc, meta, dist in zip(res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]):
            rid = cid.split("::")[0]
            hits.append({self.id_label: rid, "evidence_id": rid, "title": meta["title"], "chunk": meta["chunk"],
                         "score": round(1 - dist, 4),
                         "metadata": {k: v for k, v in meta.items() if k not in ("title", "chunk", "date_ymd")},
                         "text": doc.split("\n\n", 1)[1] if "\n\n" in doc else doc})
        return {"hits": hits}

    def get(self, record_id: str) -> dict:
        r = self.records.get(record_id)
        if r is None:
            return {"error": f"no record {record_id}"}
        return {self.id_label: r["id"], "evidence_id": r["id"], "metadata": r["meta"], "text": r["text"]}

    def list(self, limit: int = 50, **filters) -> dict:
        where = self._where(filters)
        got = self.col.get(where=where, include=["metadatas"]) if where else self.col.get(include=["metadatas"])
        seen = {}
        for m in got["metadatas"]:
            rid = m[self.id_label]
            if rid not in seen:
                seen[rid] = {self.id_label: rid, "evidence_id": rid, "title": m["title"], "date": m["date"],
                             **{k: v for k, v in m.items() if k not in ("title", "chunk", "date_ymd", "date", self.id_label)}}
        items = sorted(seen.values(), key=lambda x: (x["date"], x[self.id_label]))
        return {"total": len(items), "items": items[:max(1, min(int(limit), 200))]}


def _doc_meta(r: dict) -> dict:
    m = r["meta"]
    return {"doc_id": r["id"], "title": m["title"], "date": m["date"], "date_ymd": _ymd(m["date"]),
            "type": m.get("type", ""), "product": m.get("product", ""), "version": str(m.get("version", "")),
            "status": m.get("status", ""), "author": m.get("author", "")}


def _meeting_meta(r: dict) -> dict:
    m = r["meta"]
    return {"meeting_id": r["id"], "title": m["title"], "date": m["date"], "date_ymd": _ymd(m["date"]),
            "type": m.get("type", ""), "product": m.get("product", ""), "customer": m.get("customer", ""),
            "attendees": "; ".join(m.get("attendees", []))}


def build_boxshare(ds: Dataset) -> VectorStore:
    return VectorStore("kestrelmark-boxshare", ds.documents, _doc_meta, chunk_document, "doc_id")


def build_meetings(ds: Dataset) -> VectorStore:
    return VectorStore("kestrelmark-meetings", ds.meetings, _meeting_meta, chunk_meeting, "meeting_id")
