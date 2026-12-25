"""Questions people ask at a shop counter, answered in their language from official sources.

Every answer is written in advance in English and Hindi in app/knowledge/faq.json, with the ids of the official passages
it rests on. A question is matched by its ideas ("fee", "how much", "register"), so word order, Hinglish spelling and the
language it was asked in do not matter. No model writes the answer, and no answer means we say so.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache

from .voice.textnorm import normalize

PATH = os.path.join(os.path.dirname(__file__), "knowledge", "faq.json")
WEAK = {"what", "how", "how_much", "when", "why", "who", "where", "need", "gst", "register", "shop", "can", "without"}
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
    return {k for k, words in _book()["ideas"].items() if any(f" {w} " in norm for w in words)}


def items(text: str) -> list[dict]:
    norm = f" {normalize(text)} "
    return [i for i in _book()["items"] if any(f" {w} " in norm for w in i["words"])]


def _weight(idea: str) -> int:
    return 1 if idea in WEAK else 3


def match(text: str) -> dict | None:
    """The topic whose ideas are all in the question and say the most about it."""
    got, best = ideas(text), None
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


def answer(topic: dict, lang: str, text: str = "") -> str:
    base = topic["hi"] if lang in ("hi", "mr") else topic["en"]
    if topic["id"] == "rates":
        named = [i["hi" if lang in ("hi", "mr") else "en"] for i in items(text)]
        if named:
            return " ".join(named) + " " + topic["item_hi" if lang in ("hi", "mr") else "item_en"]
    return base
