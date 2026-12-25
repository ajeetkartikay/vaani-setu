"""Retrieval over the curated official-source passages.

Plain BM25 over title + text + keywords (no embeddings, no network): fast, deterministic, and every answer
is one of the passages in app/knowledge/sources.json, each with its official url. Hindi and Hinglish queries
are mapped to English keywords through a small glossary before scoring.
"""
from __future__ import annotations

import json
import math
import os
import re
from collections import Counter
from functools import lru_cache

from .voice.textnorm import normalize

PATH = os.path.join(os.path.dirname(__file__), "knowledge", "sources.json")

# spoken Hindi/Hinglish -> retrieval keywords
GLOSSARY = {
    "kitne din": "how long approval days", "कितने दिन": "how long approval days", "kab tak": "how long days",
    "kagaz": "documents", "kaagaz": "documents", "कागज": "documents", "dastavez": "documents", "दस्तावेज": "documents",
    "kiraya": "rent agreement", "किराया": "rent agreement", "kiraye": "rent agreement", "बिजली": "electricity bill",
    "bijli": "electricity bill", "bank": "bank account cheque", "बैंक": "bank account cheque",
    "jaldi": "fast simplified 14a", "जल्दी": "fast simplified 14a", "composition": "composition scheme",
    "कंपोजीशन": "composition scheme", "kampozishan": "composition scheme", "online": "e-commerce online",
    "dusre rajya": "inter-state", "दूसरे राज्य": "inter-state", "dusre state": "inter-state",
    "otp": "otp password", "ओटीपी": "otp password", "seema": "threshold limit", "सीमा": "threshold limit",
    "limit": "threshold limit", "register": "register registration", "panjikaran": "registration",
}

_TOKEN = re.compile(r"[a-z0-9\u0900-\u097f.]+")


def _toks(text: str) -> list[str]:
    return _TOKEN.findall(normalize(text))


@lru_cache(maxsize=1)
def corpus() -> dict:
    with open(PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    return {p["id"]: p for p in data["passages"]} | {"_as_of": data.get("as_of")}


def passage(pid: str) -> dict | None:
    return corpus().get(pid)


@lru_cache(maxsize=1)
def _index():
    docs = [p for k, p in corpus().items() if not k.startswith("_")]
    tok_docs = [_toks(f"{p['title']} {p['text']} {' '.join(p.get('keywords', []))} {' '.join(p.get('keywords', []))}")
                for p in docs]
    df = Counter(t for d in tok_docs for t in set(d))
    avg = sum(len(d) for d in tok_docs) / max(1, len(tok_docs))
    return docs, tok_docs, df, avg


def expand(query: str) -> str:
    q = normalize(query)
    extra = [v for k, v in GLOSSARY.items() if normalize(k) in q]
    return q + " " + " ".join(extra)


def search(query: str, k: int = 3, k1: float = 1.4, b: float = 0.75) -> list[dict]:
    docs, tok_docs, df, avg = _index()
    n = len(docs)
    q = _toks(expand(query))
    scored = []
    for p, d in zip(docs, tok_docs):
        tf = Counter(d)
        s = 0.0
        for t in q:
            if t not in tf:
                continue
            idf = math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5))
            s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avg))
        if s > 0:
            scored.append((s, p))
    scored.sort(key=lambda x: -x[0])
    return [dict(p, score=round(s, 3), answerable=s >= 2.0) for s, p in scored[:k]]


def cite(ids: list[str]) -> list[dict]:
    out = []
    for i in ids:
        p = passage(i)
        if p:
            out.append({"id": i, "cite": p["cite"], "url": p["url"], "title": p["title"], "verification": p.get("verification")})
    return out
