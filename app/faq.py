"""Questions people ask at a shop counter, answered in their language from official sources.

Every answer is written in advance in English and Hindi in app/knowledge/faq.json, with the ids of the official passages
it rests on. A question is matched by its ideas ("fee", "how much", "register"), so word order, Hinglish spelling and the
language it was asked in do not matter. No model writes the answer, and no answer means we say so.
"""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache

from .voice.textnorm import normalize

PATH = os.path.join(os.path.dirname(__file__), "knowledge", "faq.json")
WEAK = {"what", "how", "how_much", "when", "why", "who", "where", "need", "gst", "register", "shop", "can", "without"}
ABOUT_ITEM = re.compile(r" (par|pe|पर|पे) (kitna |कितना )?(gst|जीएसटी|tax|टैक्स) | (gst|tax) on ")      # "atta par gst"
TAX_FREE = re.compile(r"(?<= )(tax free|टैक्स फ्री)(?= )")
ENOUGH = 3          # one idea that is about something, not only "what" or "GST"


@lru_cache(maxsize=1)
def _book() -> dict:
    with open(PATH, encoding="utf-8") as fh:
        b = json.load(fh)
    b["ideas"] = {k: sorted({normalize(w) for w in v} - {""}, key=len, reverse=True) for k, v in b["ideas"].items()}
    for i in b["items"]:
        i["words"] = [normalize(w) for w in i["words"]]
    return b


def topics() -> list[dict]:
    return _book()["topics"]


def ideas(text: str) -> set[str]:
    norm = f" {normalize(text)} "
    got = {k for k, words in _book()["ideas"].items() if any(f" {w} " in norm for w in words)}
    if {"fee", "exempt"} <= got:                         # the "free" in "tax free goods" is not about a fee
        rest = TAX_FREE.sub(" ", norm)
        got -= set() if any(f" {w} " in rest for w in _book()["ideas"]["fee"]) else {"fee"}
    return got | {"rate"} if ABOUT_ITEM.search(norm) and not TAX_FREE.search(norm) else got


def items(text: str) -> list[dict]:
    norm = f" {normalize(text)} "
    return [i for i in _book()["items"] if any(f" {w} " in norm for w in i["words"])]


def _weight(idea: str) -> int:
    return 1 if idea in WEAK else 3


def match(text: str) -> dict | None:
    """The topic whose ideas are all in the question and say the most about it."""
    got, best = ideas(text), None
    if ABOUT_ITEM.search(f" {normalize(text)} ") and items(text) and not got & {"need", "can", "register", "limit"}:       # "GST on salon": its rate
        return dict(next(t for t in topics() if t["id"] == "rates"), score=ENOUGH + 1, strong=True)
    for t in topics():
        for combo in t["when"]:
            need = combo.split()
            if set(need) <= got:
                score = sum(map(_weight, need))
                if best is None or score > best[0]:
                    best = (score, t)
    if best is None:
        return None
    score, topic = best
    return dict(topic, score=score, strong=score >= ENOUGH)


ONE_ITEM = re.compile(r"(^| )(par|pe|पर|पे|on|of|for|mein|में|का|ki|ka|की)( |$)")
PERCENT = re.compile(r"(\d+(?:\.\d+)?)\s*(?:%|percent|per cent|परसेंट|प्रतिशत|फीसदी|फ़ीसदी)", re.I)


def answer(topic: dict, lang: str, text: str = "") -> str:
    x = "hi" if lang in ("hi", "mr") else "en"
    if topic["id"] == "rates":
        named = [i[x] for i in items(text)]
        if named:
            return " ".join(named) + " " + topic[f"item_{x}"]
        if ONE_ITEM.search(normalize(text)):            # one item was asked about, and it is not one we have checked
            return topic[f"item_unknown_{x}"]
    return topic[x]


def wrong_claim(topic: dict, text: str, numbers: list[float]) -> str | None:
    """A figure in the question that the official one contradicts: "the limit is 1 crore now, right?" gives "₹1 crore"."""
    if topic["id"] == "rates":
        said, true = PERCENT.findall(text), PERCENT.findall(" ".join(i["en"] for i in items(text)))
        zero = any("zero" in i["en"] or "tax-free" in i["en"] for i in items(text))
        return next((f"{p}%" for p in said if (true or zero) and p not in true and not (zero and float(p) == 0)), None)
    truth = _book()["truth"].get(topic["id"])
    if truth is None:
        return None
    if topic["id"] == "fee":
        return next((f"₹{n:,.0f}" for n in numbers if n >= 50), None)
    return next((n for n in numbers if n >= 100_000 and n / 100_000 not in truth), None)
