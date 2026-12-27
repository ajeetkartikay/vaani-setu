"""What a short answer sounds like, when the question has a known list of answers.

A speech engine in English writes "Bihar" as "be hard", "be hot" or "bihad". While a State is the answer expected, the closest
sounding State is offered back ("Is your shop in Bihar?"). It never counts until the person says yes.
"""
from __future__ import annotations

import re

from .rules import STATES
from .voice.textnorm import normalize, phonetic_key

VOWELS = set("aeiouy")
ALIKE = [set("drlt"), set("bvpf"), set("sjc"), set("kg"), set("mn")]
SAID = {  # whole utterances an English speech engine writes for a State, where the sounds alone are too far or too short
    "uttar pradesh": ["you pee", "you p", "u p", "up", "yupi", "utter pradesh", "other pradesh"], "madhya pradesh": ["m p", "mp", "em pee", "empty"], "goa": ["go a", "go ahh", "goer", "gova"],
    "assam": ["awesome", "a sum", "assume", "asam"], "haryana": ["ariana", "hurry on a", "area na"], "odisha": ["or this a", "orissa", "odyssey"], "gujarat": ["good right", "good rat", "gujrat"],
    "bihar": ["bear", "beer", "be her", "b heart", "v heart", "be heart", "the heart", "behind", "be hurt", "beehive", "vihar", "bahar", "we are", "be a"], "kerala": ["carol a", "care all a", "color"], "delhi": ["daily", "deli", "dilli", "dehli", "telly", "the lee"],
    "west bengal": ["bengal", "best bengal", "bangla"], "punjab": ["pun job", "pan job"], "jharkhand": ["jar can", "jar kind", "car can"], "tripura": ["tree pura", "three pura"], "sikkim": ["sick him", "sea kim"],
    "ladakh": ["la duck", "the duck", "ladder"], "telangana": ["tell on gana", "tell and gana"],
}
SAID = {normalize(p): state for state, ps in SAID.items() for p in ps}
CARRIER = {normalize(w) for w in """i i'm am is it it's its in from my our the a an shop store dukaan dukan state no not don't dont don t yes and so uh um said say saying here at to of na nahi nahin haan ji sir bhai
    hai hoon hun mein me main mera meri hamari ka ki se rajya wala नहीं नही ना में मे मैं से है हूँ हूं का की मेरी मेरा दुकान राज्य जी और""".split()}


def key(words: str) -> str:
    return re.sub(r"(.)\1+", r"\1", phonetic_key(words).replace(" ", "").replace("e", "i").replace("o", "u"))


def _swap(a: str, b: str) -> float:
    if a == b:
        return 0.0
    if a in VOWELS and b in VOWELS:
        return 0.2
    if a in VOWELS or b in VOWELS:
        return 1.1
    return 0.5 if any(a in g and b in g for g in ALIKE) else 1.0


def _drop(a: str) -> float:
    return 0.3 if a in VOWELS else 0.6 if a == "h" else 0.9


def distance(said: str, name: str) -> float:
    """How far apart two sounds are. Consonants carry a name; vowels and a trailing sound matter little."""
    row = [0.0]
    for c in name:
        row.append(row[-1] + _drop(c))
    for a in said:
        new = [row[0] + _drop(a)]
        for j, b in enumerate(name):
            new.append(min(new[-1] + _drop(b), row[j + 1] + _drop(a), row[j] + _swap(a, b)))
        row = new
    out = row[-1]
    if len(name) >= 5 and said.startswith(name) and len(said) - len(name) <= 3:
        out = min(out, 0.8)
    return out


_KEYS = [(key(s), s) for s in STATES] + [(key(x), y) for x, y in (("bengal", "west bengal"), ("himachal", "himachal pradesh"), ("arunachal", "arunachal pradesh"), ("andhra", "andhra pradesh"), ("kashmir", "jammu and kashmir"))]


def core(toks: list[str]) -> list[str]:
    """The answer without the words around it: "no I am from be hard" gives "be hard"."""
    a, b = 0, len(toks)
    while a < b and toks[a] in CARRIER:
        a += 1
    while b > a and toks[b - 1] in CARRIER:
        b -= 1
    return toks[a:b]


def states_like(toks: list[str]) -> tuple[str | None, list[str]]:
    """(the State this most likely was, the nearest few to offer). Only for a short answer to "which State?"."""
    part = core(toks)
    whole = " ".join(toks)
    for text in (whole, " ".join(part)):
        if text in SAID:
            return SAID[text], [SAID[text]]
    if not part or len(part) > 8 or any(c.isdigit() for w in part for c in w):
        return None, []
    said = key(" ".join(part))
    if len(said) < 3:
        return None, []
    best: dict[str, float] = {}
    for k, state in _KEYS:
        n = sum(c not in VOWELS for c in k)
        score = distance(said, k) / max(n, 2)
        best[state] = min(score, best.get(state, 9.0))
    ranked = sorted(best, key=best.get)
    first, second = ranked[0], ranked[1]
    sure = best[first] <= 0.3 and best[second] - best[first] >= 0.12
    return (first if sure else None), [s for s in ranked[:4] if best[s] <= 0.62]


SHORT = {  # a one or two word answer that the microphone wrote as another word
    "supply_kind": {"goods": ["good", "gods", "god", "guts", "gutz", "could", "foods", "hoods", "goods only"], "services": ["service is", "surface", "surfaces", "sir vis", "server"], "both": ["boat", "boats", "bot", "bought", "bose", "booth", "bowl", "vote"]},
    "yes": {"yes": ["yas", "yess", "yesh", "yep yes", "s", "yet", "guess", "chess"], "no": ["know", "nou", "now", "noo", "note", "snow", "new"]},
    "premises": {"rented": ["rent it", "renter", "rendered", "vented", "rent id"], "own": ["owned", "on", "won", "home own", "my owned"], "family": ["femily", "family is"]},
}
SHORT = {k: {normalize(x): say for say, xs in v.items() for x in xs} for k, v in SHORT.items()}
_LAKH = re.compile(r"(?i)(?<![\w.])(\d[\d.,]*|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)\s+(lack|lacks|luck|lock|locks|lag|leg|like|lakhs?|lark|lac|lacs)\b")
_CRORE = re.compile(r"(?i)(?<![\w.])(\d[\d.,]*|one|two|three|four|five|six|seven|eight|nine|ten)\s+(core|cores|crow|crores?|karor|caror|grow|chrome|corer)\b")


def repair(text: str, asked: str | None, waiting: bool) -> str:
    """Spoken words put right for the question on the table. `waiting` means a yes or no is expected."""
    if asked in ("turnover_current", "turnover_last", "service_income", "b2b_monthly_tax") or waiting:
        text = _CRORE.sub(r"\1 crore", _LAKH.sub(r"\1 lakh", text))
    said = normalize(text)
    if waiting and said in SHORT["yes"]:
        return SHORT["yes"][said]
    return SHORT.get("premises" if asked in ("premises", "docs") else asked or "", {}).get(said, text) if not waiting else text
