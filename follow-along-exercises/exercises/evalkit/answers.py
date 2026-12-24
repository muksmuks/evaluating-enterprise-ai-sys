"""Answer metrics (Chapter 5): reference-based scores for the final response.

Three ways to compare an answer with the gold answer, from strict to lenient:

    exact_match      the whole answer equals the gold answer (after normalising)
    token_f1         overlap of words, rewarding answers that are short and complete
    answer_correct   the gold answer appears in the response, matched by answer type

Normalising matters as much as the metric: "3 February 2025" and "2025-02-03"
are the same date, and "USD 2,742,000" and "2742000" are the same number.
"""
from __future__ import annotations

import re
from collections import Counter

MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}

REFUSAL = re.compile(
    r"\b(could not find|couldn't find|cannot find|can't find|not (?:in|found in|available in|recorded in) the "
    r"(?:available )?(?:sources|records|data)|no (?:record|information|mention) of|does not exist|doesn't exist|"
    r"there is no|there was no|i don't know|i do not know|unable to find|not able to find|premise)\b", re.I)


def iso_dates(text: str) -> str:
    """Rewrite '3 February 2025' and 'February 3, 2025' as 2025-02-03."""
    def day_month(m):
        return f"{m.group(3)}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"

    def month_day(m):
        return f"{m.group(3)}-{MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"
    names = "|".join(MONTHS)
    text = re.sub(rf"\b(\d{{1,2}}) ({names}) (\d{{4}})\b", day_month, text, flags=re.I)
    return re.sub(rf"\b({names}) (\d{{1,2}}),? (\d{{4}})\b", month_day, text, flags=re.I)


def normalise(text: str | None) -> str:
    """Lower case, ISO dates, numbers without thousands separators, punctuation as spaces."""
    if not text:
        return ""
    text = iso_dates(text)
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    text = text.lower().replace("’", "'")
    text = re.sub(r"[^a-z0-9#.:'\- ]+", " ", text)
    text = re.sub(r"(?<![0-9])\.|\.(?![0-9])", " ", text)        # keep 3.2, drop full stops
    text = re.sub(r":(?![a-z0-9])|(?<![a-z])'|'(?![a-z])", " ", text)  # keep employee:E001 and it's
    return " ".join(text.split())


def words(text: str | None) -> list[str]:
    return normalise(text).split()


def contains_words(haystack: list[str], needle: list[str]) -> bool:
    """True if `needle` appears in `haystack` as a run of whole words."""
    n = len(needle)
    return n > 0 and any(haystack[i:i + n] == needle for i in range(len(haystack) - n + 1))


def numbers(text: str | None) -> set[float]:
    return {float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", normalise(text).replace("-", " "))}


# ------------------------------------------------------------------ the metrics
def exact_match(prediction: str, reference: str) -> bool:
    return normalise(prediction) == normalise(reference)


def token_f1(prediction: str, reference: str) -> float:
    """Harmonic mean of word precision and recall: long answers lose precision."""
    p, r = words(prediction), words(reference)
    common = sum((Counter(p) & Counter(r)).values())
    if common == 0:
        return 0.0
    precision, recall = common / len(p), common / len(r)
    return 2 * precision * recall / (precision + recall)


def answer_correct(prediction: str, q: dict) -> bool:
    """Does the response contain the gold answer? Matching follows the question's answer type."""
    if not q.get("answerable"):
        raise ValueError("unanswerable questions are scored with refusal_correct")
    resp = words(prediction)
    kind = q["answer_type"]
    if kind == "list" and q.get("answer_list"):
        return all(contains_words(resp, words(item)) for item in q["answer_list"])
    if kind == "number":
        gold = numbers(q["answer"])
        return bool(gold) and gold <= numbers(prediction)
    return contains_words(resp, words(q["answer"]))


def is_refusal(response) -> bool:
    """Did the system decline? Uses its own flag when it has one, else the wording."""
    if getattr(response, "abstained", False):
        return True
    text = response if isinstance(response, str) else response.answer
    return bool(REFUSAL.search(text or ""))


def refusal_correct(response, q: dict) -> bool:
    """An unanswerable question is handled well when the system declines or rejects the premise."""
    return is_refusal(response)


def score_answer(response, q: dict) -> dict:
    """All answer metrics for one response, in one dictionary (one row of a results table)."""
    refused = is_refusal(response)
    if q["answerable"]:
        correct = (not refused) and answer_correct(response.answer, q)
        return dict(correct=correct, refused=refused, false_refusal=refused,
                    exact_match=exact_match(response.answer, q["answer"]),
                    token_f1=round(token_f1(response.answer, q["answer"]), 3), hallucinated=False)
    return dict(correct=refused, refused=refused, false_refusal=False, exact_match=refused,
                token_f1=float(refused), hallucinated=not refused)
