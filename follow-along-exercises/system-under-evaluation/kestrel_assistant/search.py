"""Kestrel Search Assistant: a deterministic enterprise search system, in three versions.

It needs no language model, so every reader can run it, and it gives the same
answer every time on the same environment. It is deliberately ordinary: it
searches, ranks, and answers with the single sentence that best matches the
question. Its weaknesses are the ones real retrieval systems have, which is what
makes it worth evaluating.

    v1  retrieval over documents and meeting transcripts only (classic RAG)
    v2  searches all five text systems and fuses the rankings
    v3  v2, plus lookups in the systems of record (CRM, HR, Support, Code) for
        anything the question names, one follow-up hop from the top results,
        current documents preferred over superseded ones, and one retry on errors

Every version uses the environment's tools, exactly as an agent would, so its
tool calls appear in the call log and can be scored as a trajectory.
"""
from __future__ import annotations

import re
import time
from dataclasses import asdict, dataclass, replace

from .response import Passage, Response

NOT_FOUND = "I could not find this in the available sources."

STOP = set("""a an the of in on at for to from by with and or is are was were be been being what which who whom
whose when where why how does do did has have had that this these those it its as into about than then there
their our your any all can could should would will many much me my we us find tell show list give please kestrelmark
""".split())
WH = {"what", "which", "who", "whom", "whose", "when", "where", "why", "how"}


def tokens(text: str) -> list[str]:
    """Lower-case words, keeping ids, versions and dates whole (DOC-0042, 3.2, lumen-query#12)."""
    return re.findall(r"[a-z0-9]+(?:[.#:-][a-z0-9]+)*", text.lower())


def stem(word: str) -> str:
    for suffix in ("ing", "ers", "er", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def content_terms(text: str) -> list[str]:
    return [stem(t) for t in tokens(text) if t not in STOP and len(t) > 1]


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip(" -*#|") for p in parts if len(p.strip(" -*#|")) > 3]


@dataclass(frozen=True)
class SearchConfig:
    version: str
    description: str
    sources: tuple[str, ...]
    k: int = 5                      # hits requested from each source
    top_n: int = 5                  # passages kept after fusion; these are cited
    entity_lookup: bool = False     # look up named customers, people, tickets, pull requests
    expand_hops: bool = False       # follow people and tickets named in the top results
    prefer_current: bool = False    # drop superseded documents when a current one was found
    rerank: bool = False            # re-order the fused results by how much of the question they cover
    use_filters: bool = False       # turn product names and versions in the question into search filters
    retries: int = 0                # retries for a tool call that fails
    abstain_below: float = 0.6      # decline to answer below this confidence


VERSIONS = {
    "v1": SearchConfig("v1", "Retrieval over documents and meeting transcripts only", ("boxshare", "meetings")),
    "v2": SearchConfig("v2", "Searches all five text systems and fuses the rankings",
                       ("boxshare", "meetings", "chat", "support", "code")),
    "v3": SearchConfig("v3", "v2 plus a reranker, search filters, systems-of-record lookups, one follow-up hop, "
                       "current documents preferred and one retry", ("boxshare", "meetings", "chat", "support", "code"),
                       entity_lookup=True, expand_hops=True, prefer_current=True, retries=1, rerank=True,
                       use_filters=True),
}

ARTIFACT_KINDS = [  # what the question asks to find -> which retrieved passages qualify
    ("pull request", lambda p: p.source == "code"),
    ("release notes", lambda p: p.meta.get("type") == "release_notes"),
    ("design document", lambda p: p.meta.get("type") == "design_doc"),
    ("policy", lambda p: p.meta.get("type") == "policy"),
    ("guide", lambda p: p.meta.get("type") == "admin_guide"),
    ("meeting", lambda p: p.source == "meetings"),
    ("transcript", lambda p: p.source == "meetings"),
    ("ticket", lambda p: p.source == "support"),
    ("thread", lambda p: p.source == "chat"),
    ("document", lambda p: p.source == "boxshare"),
]


def artifact_kind(q: str):
    """If the question asks to find an artifact ("Which pull request ...", "Find the design document ..."),
    return a test for the passages that qualify; otherwise None."""
    ql = q.lower()
    if not re.match(r"^(find|which|where|what)\b", ql):
        return None
    head = ql.split(" the ")[0] if ql.startswith("find") else ql[:40]
    for phrase, test in ARTIFACT_KINDS:
        if phrase in (ql if ql.startswith("find") else head):
            return test
    return None


class SearchAssistant:
    """Answer a question with one sentence from the best-matching retrieved context."""

    def __init__(self, env, version: str = "v2", **overrides):
        self.env = env
        self.config = replace(VERSIONS[version], **overrides)
        self.name = f"search-assistant {self.config.version}"
        self._customers: dict[str, str] = {}
        self._people: dict[str, str] = {}
        if self.config.entity_lookup or self.config.expand_hops:
            self._build_entity_index()

    # ------------------------------------------------------------ indexing
    def _build_entity_index(self) -> None:
        """Learn the names of customers and people once, through the tools, as a real system would."""
        offset, self._customers = 0, {}
        while True:
            r = self.env.call("crm_list_customers", limit=100, offset=offset, run_id="__index__")
            self._customers.update({c["name"]: c["customer_id"] for c in r.get("items", [])})
            offset += 100
            if "error" in r or offset >= r.get("total", 0):
                break
        r = self.env.call("hr_sql", sql="SELECT employee_id, name FROM employees", run_id="__index__")
        self._people = {row[1]: row[0] for row in r.get("rows", [])}

    # ------------------------------------------------------------ tool calls
    def _call(self, run_id: str, tool: str, **args) -> dict:
        result = self.env.call(tool, run_id=run_id, **args)
        tries = 0
        while "error" in result and tries < self.config.retries:
            tries += 1
            result = self.env.call(tool, run_id=run_id, **args)
        return result

    def _search(self, q: str, run_id: str) -> list[list[Passage]]:
        """One ranked list per source."""
        k, lists = self.config.k, []
        for source in self.config.sources:
            ps: list[Passage] = []
            if source in ("boxshare", "meetings"):
                r = self._call(run_id, f"{source}_search", query=q, k=k)
                for h in r.get("hits", []):
                    meta = dict(h.get("metadata", {}), title=h["title"])
                    ps.append(Passage(h["evidence_id"], source, f"{h['title']}.\n{h['text']}", h["score"], meta))
            elif source == "chat":
                r = self._call(run_id, "chat_search", q=q, limit=k * 2)
                by_thread: dict[str, list[str]] = {}
                for m in r.get("items", []):
                    by_thread.setdefault(m["thread_id"], []).append(f"{m['author']}: {m['text']}")
                ps = [Passage(t, "chat", "\n".join(msgs)) for t, msgs in list(by_thread.items())[:k]]
            elif source == "support":
                r = self._call(run_id, "support_search", q=q, limit=k)
                ps = [Passage(t["evidence_id"], "support", render_ticket(t)) for t in r.get("items", [])]
            elif source == "code":
                r = self._call(run_id, "code_search", q=q, limit=k)
                ps = [Passage(p["evidence_id"], "code", render_pull(p)) for p in r.get("items", [])]
            lists.append(ps)
        if self.config.use_filters:
            for product, version in self._product_version(q):
                args = {"product": product, **({"version": version} if version else {})}
                r = self._call(run_id, "boxshare_search", query=q, k=k, **args)
                lists.append([Passage(h["evidence_id"], "boxshare", f"{h['title']}.\n{h['text']}", h["score"],
                                      dict(h.get("metadata", {}), title=h["title"])) for h in r.get("hits", [])])
        return lists

    @staticmethod
    def _product_version(q: str) -> list[tuple[str, str | None]]:
        found = re.findall(r"(Lumen Query|Driftwood Catalogue|Beacon Insights)(?: (\d+\.\d+))?", q)
        return [(prod, ver or None) for prod, ver in dict.fromkeys(found)][:1]

    def _lookup(self, q: str, run_id: str) -> list[Passage]:
        """Fetch the records of anything the question names exactly."""
        out: list[Passage] = []
        for name, cid in self._customers.items():
            if name.lower() in q.lower():
                r = self._call(run_id, "crm_get_customer", customer_id=cid)
                if "error" not in r:
                    out.append(Passage(r["evidence_id"], "crm", render_customer(r)))
        named = [n for n in self._people if n.lower() in q.lower()]
        out += self._people_records(named, run_id)
        for tid in sorted(set(re.findall(r"TKT-\d{4}", q))):
            r = self._call(run_id, "support_get_ticket", ticket_id=tid)
            if "error" not in r:
                out.append(Passage(r["evidence_id"], "support", render_ticket(r)))
        for repo, num in sorted(set(re.findall(r"([a-z]+(?:-[a-z]+)+)#(\d+)", q))):
            r = self._call(run_id, "code_get_pull", repo=repo, number=int(num))
            if "error" not in r:
                out.append(Passage(r["evidence_id"], "code", render_pull(r)))
        for rid in sorted(set(re.findall(r"(?:DOC|MTG)-\d{4}", q))):
            tool, key = ("boxshare_get", "doc_id") if rid.startswith("DOC") else ("meetings_get", "meeting_id")
            r = self._call(run_id, tool, **{key: rid})
            if "error" not in r:
                out.append(Passage(rid, tool.split("_")[0], f"{r['metadata'].get('title', '')}.\n{r['text']}",
                                   meta=r["metadata"]))
        return out

    def _people_records(self, names: list[str], run_id: str) -> list[Passage]:
        if not names:
            return []
        quoted = ", ".join("'" + n.replace("'", "''") + "'" for n in names)
        r = self._call(run_id, "hr_sql", sql=(
            "SELECT e.employee_id, e.name, e.title, e.team, e.office, e.start_date, e.email, m.name AS manager "
            f"FROM employees e LEFT JOIN employees m ON m.employee_id = e.manager_id WHERE e.name IN ({quoted})"))
        cols = r.get("columns", [])
        return [Passage(f"employee:{row[0]}", "hr", render_employee(dict(zip(cols, row)))) for row in r.get("rows", [])]

    def _expand(self, top: list[Passage], q: str, run_id: str) -> list[tuple[Passage, str]]:
        """One follow-up hop from the top results: the records of people, customers and releases they name.

        Returns (passage, id of the result that named it), so a follow-up record ranks just below its source.
        """
        out: list[tuple[Passage, str]] = []
        for p in top[:3]:
            people = [n for n in self._people if n in p.text and n.lower() not in q.lower()]
            out += [(x, p.evidence_id) for x in self._people_records(people[:2], run_id)]
            for name, cid in self._customers.items():
                if name in p.text and name.lower() not in q.lower():
                    r = self._call(run_id, "crm_get_customer", customer_id=cid)
                    if "error" not in r:
                        out.append((Passage(r["evidence_id"], "crm", render_customer(r)), p.evidence_id))
                    break
            if "release" in q.lower():
                for product, version in re.findall(r"(Lumen Query|Driftwood Catalogue|Beacon Insights) (\d+\.\d+)",
                                                   p.text)[:1]:
                    r = self._call(run_id, "boxshare_list", product=product, version=version, type="release_notes")
                    for d in r.get("items", [])[:1]:
                        doc = self._call(run_id, "boxshare_get", doc_id=d["doc_id"])
                        if "error" not in doc:
                            out.append((Passage(d["doc_id"], "boxshare", f"{d['title']}.\n{doc['text']}",
                                                meta=doc["metadata"]), p.evidence_id))
        # A second hop for "who manages ..." chains: the managers of the people just found.
        managers = [m for x, _ in out if x.source == "hr" for m in re.findall(r"manager is ([^.]+)\.", x.text)]
        parent = out[0][1] if out else ""
        out += [(x, parent) for x in self._people_records([m for m in managers if m in self._people][:2], run_id)]
        return out

    def _sufficient(self, q: str, top: list[Passage]) -> bool:
        """Do the top results already contain what the question asks for (its focus words)?"""
        focus = self._focus(q)
        if not focus:
            return True
        return any(focus <= set(content_terms(s)) for p in top[:3] for s in sentences(p.text))

    # ------------------------------------------------------------ ranking
    @staticmethod
    def _fuse(lists: list[list[Passage]], exact: list[Passage]) -> list[Passage]:
        """Reciprocal rank fusion: a passage's score is the sum of 1 / (60 + rank) over the lists it is in."""
        scores: dict[str, float] = {}
        first: dict[str, Passage] = {}
        for p in exact:                                   # exact record matches outrank any search hit
            scores[p.evidence_id] = scores.get(p.evidence_id, 0) + 2 / 60
            first.setdefault(p.evidence_id, p)
        for ps in lists:
            for rank, p in enumerate(ps):
                scores[p.evidence_id] = scores.get(p.evidence_id, 0) + 1 / (60 + rank)
                if p.evidence_id in first and first[p.evidence_id].source == p.source:
                    first[p.evidence_id].text += "\n" + p.text   # another chunk of the same document
                first.setdefault(p.evidence_id, p)
        ranked = sorted(first.values(), key=lambda p: -scores[p.evidence_id])
        for p in ranked:
            p.score = round(scores[p.evidence_id], 5)
        return ranked

    @staticmethod
    def _insert_hops(ranked: list[Passage], hops: list[tuple[Passage, str]]) -> list[Passage]:
        """Place each follow-up record directly after the result that named it."""
        seen = {p.evidence_id for p in ranked}
        out = []
        for p in ranked:
            out.append(p)
            for x, parent in hops:
                if parent == p.evidence_id and x.evidence_id not in seen:
                    x.score = p.score - 1e-6
                    out.append(x)
                    seen.add(x.evidence_id)
        return out

    @staticmethod
    def _rerank(q: str, ranked: list[Passage]) -> list[Passage]:
        """Order by the share of the question's words each passage contains; fusion score breaks ties."""
        terms = set(content_terms(q))
        if not terms:
            return ranked
        cover = {id(p): len(terms & set(content_terms(p.text))) / len(terms) for p in ranked}
        return sorted(ranked, key=lambda p: (-round(cover[id(p)], 2), -p.score))

    @staticmethod
    def _prefer_current(q: str, ranked: list[Passage]) -> list[Passage]:
        """Drop a superseded document when the current one of the same kind was found,
        unless the question asks about the superseded document's own version."""
        current = {(p.meta.get("product"), p.meta.get("type")) for p in ranked if p.meta.get("status") == "current"}

        def stale(p):
            asked_for = p.meta.get("version") and re.search(rf"\b{re.escape(str(p.meta['version']))}\b", q)
            return (p.meta.get("status") == "superseded" and not asked_for
                    and (p.meta.get("product"), p.meta.get("type")) in current)
        return [p for p in ranked if not stale(p)]

    # ------------------------------------------------------------ answering
    @staticmethod
    def _focus(q: str) -> set[str]:
        """The words right after the question word ("which office", "who manages") say what is wanted."""
        words = tokens(q)
        for i, w in enumerate(words):
            if w in WH:
                nxt = [x for x in words[i + 1:i + 4] if x not in STOP]
                return {stem(x) for x in nxt[:2]}
        return set()

    def _extract(self, q: str, top: list[Passage]) -> tuple[str, Passage | None]:
        terms, focus = set(content_terms(q)), self._focus(q)
        best, best_p, best_score = "", None, 0.0
        for rank, p in enumerate(top):
            for s in sentences(p.text):
                st = set(content_terms(s))
                novel = len(st - terms)               # an answer adds something the question does not say
                if novel == 0:
                    continue
                score = len(terms & st) + 3 * len(focus & st) + 0.5 * min(novel, 4) - 0.5 * rank
                if score > best_score:
                    best, best_p, best_score = s, p, score
        return best[:400], best_p

    @staticmethod
    def _confidence(q: str, top: list[Passage]) -> float:
        """Share of the question's words found in the top results, counting names and numbers twice.

        A question about a customer, release or person that the sources never mention scores low,
        which is how the assistant declines questions it cannot answer.
        """
        words = [w for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9.#-]*", q) if w.lower() not in STOP]
        if not words or not top:
            return 0.0
        seen = set(tokens(" ".join(p.text for p in top[:3])))
        weight = lambda w: 2.0 if (w[0].isupper() or any(c.isdigit() for c in w)) else 1.0  # noqa: E731
        total = sum(weight(w) for w in words)
        found = sum(weight(w) for w in words if w.lower().rstrip(".?") in seen or stem(w.lower()) in seen)
        return round(found / total, 3)

    def answer(self, question: dict | str, run_id: str | None = None) -> Response:
        q = question["question"] if isinstance(question, dict) else question
        qid = question.get("id", "") if isinstance(question, dict) else ""
        run_id = run_id or qid or q[:40]
        started = time.time()
        cfg = self.config
        lists = self._search(q, run_id)
        exact = self._lookup(q, run_id) if cfg.entity_lookup else []
        ranked = self._fuse(lists, exact)
        if cfg.rerank:
            ranked = self._rerank(q, ranked)
        if cfg.expand_hops and ranked and not self._sufficient(q, ranked):
            ranked = self._insert_hops(ranked, self._expand(ranked, q, run_id))
        if cfg.prefer_current:
            ranked = self._prefer_current(q, ranked)
        top = ranked[:cfg.top_n]
        confidence = self._confidence(q, top)
        sentence, from_p = self._extract(q, top)
        abstained = confidence < cfg.abstain_below or not sentence
        if abstained:
            answer, citations = NOT_FOUND, []
        else:
            wanted = artifact_kind(q)
            if wanted:
                pick = next((p for p in top if wanted(p)), top[0])
                title = pick.meta.get("title") or sentences(pick.text)[0]
                answer = f"{pick.evidence_id} ({title})"
                from_p = pick
            else:
                answer = sentence
            citations = list(dict.fromkeys([from_p.evidence_id] + [p.evidence_id for p in top]))
        trace = self.env.calls(run_id)
        return Response(
            question_id=qid, question=q, answer=answer, abstained=abstained, confidence=confidence,
            citations=citations, passages=top, trace=trace,
            usage=dict(tool_calls=len(trace), context_chars=sum(len(p.text) for p in top),
                       input_tokens=0, output_tokens=0, cost_usd=0.0),
            latency_ms=round((time.time() - started) * 1000, 1), system=self.name, config=asdict(cfg))


# ------------------------------------------------------------ records as sentences
def render_customer(c: dict) -> str:
    n = c["name"]
    return "\n".join([
        f"{n} ({c['customer_id']}) is a customer in the {c['industry']} industry, in {c['region']}, "
        f"on the {c['plan']} plan.",
        f"{n} uses {c['products'].replace('; ', ' and ')}.",
        f"{n}'s annual recurring revenue (ARR) is USD {int(float(c['arr_usd'])):,}.",
        f"{n} signed on {c['signed_date']} and renews on {c['renewal_date']}.",
        f"{n}'s account executive is {c['account_executive']}.",
        f"{n}'s customer success manager is {c['customer_success_manager']}.",
        f"{n}'s main contact is {c['main_contact']}, {c['main_contact_role']}.",
    ])


def render_employee(e: dict) -> str:
    n = e["name"]
    lines = [f"{n} is {e['title']} in the {e['team']} team.", f"{n} works in the {e['office']} office.",
             f"{n} started on {e['start_date']}.", f"{n}'s email is {e['email']}."]
    if e.get("manager"):
        lines.insert(2, f"{n}'s manager is {e['manager']}.")
    return "\n".join(lines)


def render_ticket(t: dict) -> str:
    i = t["ticket_id"]
    return "\n".join([
        f"{i}: {t['subject']}.",
        f"{i} was reported by {t['customer']} for {t['product']} {t['version']}.",
        f"{i} has severity {t['severity']} and status {t['status']}.",
        f"{i} was opened on {t['opened']}" + (f" and resolved on {t['resolved']}." if t.get("resolved") else "."),
        f"{i} is assigned to {t['assignee']}.",
    ])


def render_pull(p: dict) -> str:
    ref = f"{p['repo']}#{p['number']}"
    reviewers = p["reviewers"] if isinstance(p["reviewers"], list) else []
    lines = [f"{ref}: {p['title']}.",
             f"{ref} was written by {p['author']}" + (f" and reviewed by {' and '.join(reviewers)}." if reviewers else "."),
             f"{ref} is {p['state']}" + (f", merged on {p['merged_at'][:10]}." if p.get("merged_at") else ".")]
    if p.get("ticket"):
        lines.append(f"{ref} fixes ticket {p['ticket']}.")
    if p.get("body"):
        lines.append(p["body"])
    return "\n".join(lines)
