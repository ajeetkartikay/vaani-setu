"""The demo's whole API as plain functions: JSON-ready values in, JSON-ready values out.

The same functions serve two builds. `app.main` wraps them in FastAPI. The public demo runs them inside the visitor's own
browser (Pyodide), so nothing that is typed there reaches a server. Neither build has logic of its own.
"""
from __future__ import annotations

import copy
import json
import os
import uuid
from functools import lru_cache

from . import dialog, llm, pack, replies as R, replies_screen as S, retrieval
from .rules import STATES, rulebook
from .understand import hear

FACT_VALUES = {
    "supply_kind": {"goods", "services", "both"}, "premises": {"own", "rented", "no_agreement", "consent", "inherited"},
}


CHIPS = {        # what can be tapped under an open question: (kind, English label, Hindi label, what it says to the engine)
    "supply_kind": [("", "Goods", "सामान", "goods"), ("", "Services", "सेवा", "services"), ("", "Both", "दोनों", "both")],
    "docs": [("", "My own", "अपनी", "own"), ("", "Rented", "किराये की", "rented"), ("", "Family member's", "परिवार की", "family"),
             ("", "No agreement", "कोई एग्रीमेंट नहीं", "no agreement")],
    "turnover_last": [("", "New shop this year", "इसी साल शुरू हुई", "new shop"), ("", "I don't know", "पता नहीं", "I don't know")],
    "b2b_monthly_tax": [("", "Only ordinary customers", "सिर्फ़ आम ग्राहक", "zero"), ("", "I don't know", "पता नहीं", "I don't know")],
    "turnover_current": [("", "I don't know", "पता नहीं", "I don't know")], "service_income": [("", "I don't know", "पता नहीं", "I don't know")],
}
CHIPS["premises"] = CHIPS["docs"]
BUSY_STATES = ["uttar pradesh", "bihar", "delhi", "maharashtra", "madhya pradesh", "rajasthan", "gujarat", "west bengal"]
ASKS_YES_NO = dialog.BOOL_SLOTS | {"agreement", "papers"}


def chip(kind: str, en: str, hi: str, say: str) -> dict:
    return {"kind": kind, "en": en, "hi": hi, "say": say}


def choices(s: dict) -> list[dict]:
    """The answers that fit the question on the table. Yes and No only when it can be answered with yes or no."""
    yes, no = chip("yes", "Yes", "हाँ", "yes"), chip("no", "No", "नहीं", "no")
    if s["pending"]:
        return [yes, no]
    if s["clarify"] == "supply_kind":
        return [chip("", "Yes, that too", "हाँ, वह भी", "both"), chip("", "No, only goods", "नहीं, सिर्फ़ सामान", "goods")]
    if s["asked"] in ASKS_YES_NO:
        return [yes, no, chip("dunno", "I don't know", "पता नहीं", "I don't know")]
    if s["asked"] == "state":
        return [chip("", R.state_name(x, "en"), R.state_name(x, "hi"), x) for x in dict.fromkeys([*s.get("near", []), *BUSY_STATES, *STATES])]
    return [chip(*c) for c in CHIPS.get(s["asked"] or "", [])]


def _both(sid: str, run) -> dict:
    """Run one step in the person's language and, on a copy that is then thrown away, in the other one.

    The screen can then switch the whole conversation between Hindi and English at once. Same rules, same templates."""
    s = dialog.SESSIONS[sid]
    other = "en" if s.lang != "en" else "hi"
    twin = copy.deepcopy(s)         # a name of its own: a second tap can arrive while this one is being worked out
    twin.id, twin.lang, twin.lang_locked, twin.consent = f"{sid}-{uuid.uuid4().hex[:8]}", other, True, {}
    r = run(sid)
    if r.get("metrics", {}).get("llm_ms"):          # a model worded this one, so there is no template for the other language
        return _finish(r, {s.lang: r["say"], other: r["say"]})
    dialog.SESSIONS[twin.id] = twin
    try:
        return _finish(r, {s.lang: r["say"], other: run(twin.id)["say"]})
    finally:
        del dialog.SESSIONS[twin.id]


def start(lang: str = "hi") -> dict:
    """A conversation stays in the language that was picked, whatever language the person speaks."""
    s, r = dialog.new_session(lang)
    s.lang_locked = True
    r["session"] = s.public()
    return _finish(r, {x: R.say("greet", x) for x in {"en", "hi", s.lang}})


def _best(sid: str, text: str, others: list[str]) -> str:
    """Speech engines offer several guesses. Take the first one that answers the question. A later guess wins only when it
    says everything the first one says and also gives what was asked: "Behar" lost the State, "Bihar" has it."""
    asked, first = dialog.SESSIONS[sid].asked, None
    for guess in [text, *others[:4]]:
        h = hear(str(guess)[:1000], asked)
        if not (h.facts or h.yes or h.no or h.docs_have or h.docs_missing or h.premises or h.unknown or h.question or h.otp):
            continue
        if first is None:
            first = (str(guess), h)
            if asked in h.facts and not h.place_guess or h.yes or h.no or h.question or h.otp:
                break
        elif asked in h.facts and not h.place_guess and first[1].place_guess:
            return str(guess)                       # "be hard" only sounds like a State; this guess names one
        elif asked in h.facts and first[1].facts.items() <= h.facts.items():
            return str(guess)
    return first[0] if first else text


def turn(sid: str, text: str, source: str = "typed", confidence: float | None = None, others: list | None = None) -> dict:
    """One line from the person."""
    heard = _best(sid, text, others or [])
    r = _both(sid, lambda x: dialog.turn(x, heard[:1000], source=source, confidence=confidence))
    s = dialog.SESSIONS[sid]
    guess = hear(heard, "state")
    if source == "voice" and s.pending.get("state") and set(s.pending) == {"state"} and (guess.place_guess or s.lang == "en" and dialog.has_devanagari(heard)):
        heard = R.state_name(s.pending["state"], s.lang)          # show what was understood, not the odd words the microphone wrote
    r["text"] = heard
    return r


def set_lang(sid: str, lang: str) -> dict:
    s = dialog.SESSIONS[sid]
    if lang in dialog.LANGS:
        s.lang, s.lang_locked = lang, True
    return _finish({"say": "", "session": s.public(), "citations": [], "artifact": None}, {})


def set_consent(sid: str, cloud_llm: bool) -> dict:
    """Only on a server that has a language model set up: may questions be sent to it?"""
    s = dialog.SESSIONS[sid]
    s.consent["cloud_llm"] = bool(cloud_llm)
    return _finish({"say": "", "session": s.public(), "citations": [], "artifact": None}, {})


def ask_again(sid: str, fact: str) -> dict:
    s = dialog.SESSIONS[sid]
    if getattr(s.facts, fact, None) is None or not dialog.can_ask(fact):
        raise ValueError("unknown answer")
    return _both(sid, lambda x: dialog.ask_again(x, fact))


def set_doc(sid: str, doc: str, status: str) -> dict:
    if doc not in R.DOC_LABEL or status not in ("have", "missing", "unconfirmed"):
        raise ValueError("unknown document or status")
    dialog.set_doc(sid, doc, status)
    return _finish({"say": "", "session": dialog.SESSIONS[sid].public(), "citations": [], "artifact": None}, {})


def dossier(sid: str) -> dict:
    return pack.build(dialog.SESSIONS[sid])


def dossier_text(sid: str) -> str:
    return pack.to_markdown(pack.build(dialog.SESSIONS[sid]))


def source(pid: str) -> dict:
    p = retrieval.passage(pid)
    if not p or pid.startswith("_"):
        raise KeyError(pid)
    return p


@lru_cache(maxsize=1)
def demos() -> list[dict]:
    with open(os.path.join(os.path.dirname(__file__), "knowledge", "demos.json"), encoding="utf-8") as fh:
        return json.load(fh)["demos"]


EAR = lambda: False          # noqa: E731  app.main says whether this server can pass speech on to Sarvam


def about() -> dict:
    book = rulebook()
    return {"rules": len(book["rules"]), "ruleset": book["version"], "effective_from": book["effective_from"],
            "sources_as_of": retrieval.corpus()["_as_of"], "languages": list(dialog.LANGS), "demos": demos(), "llm": llm.enabled(), "ear": EAR()}


def _finish(r: dict, says: dict) -> dict:
    """Add what the screen needs in both languages, so the client holds no wording about the law."""
    s = r["session"]
    r["say_by"] = says
    s["choices"] = choices(s)
    # An English recogniser hardly knows the names of Indian States; after a miss the next try listens in the other language.
    other = {"en": "hi", "hi": "en"}.get(s["lang"], s["lang"])
    s["ear"] = other if s["misses"] % 2 and (s["asked"] == "state" or s["pending"]) else s["lang"]
    names = R.SLOT_NAME
    s["fact_rows"] = [{"fact": k, "name": names[k], "name_hi": S.NAME_HI[k], "value": R.slot_value(k, v, "en"), "value_hi": R.slot_value(k, v, "hi"),
                       "can_change": dialog.can_ask(k)}
                      for k, v in s["facts"].items() if v not in (None, []) and k in names]
    s["pending_rows"] = [{"fact": k, "name": names[k], "value": R.slot_value(k, v, "en")} for k, v in s["pending"].items() if k in names]
    for d in s["documents"]:
        d["label_en"], d["label_hi"] = R.doc_label(d["doc"], "en"), R.doc_label(d["doc"], "hi")
        for x in ("en", "hi"):
            d[f"note_{x}"], d[f"fix_{x}"] = R.doc_note(d["note"], x), R.doc_fix(d["doc"], x)
    if s["impact"]:
        def row(f, lang):
            return {"name": (S.NAME_HI if lang == "hi" else names).get(f["fact"], f["fact"]), "from": R.slot_value(f["fact"], f["from"], lang),
                    "to": R.slot_value(f["fact"], f["to"], lang)}
        s["impact"] = dict(s["impact"], changes=[row(f, "en") for f in s["impact"]["facts"]], changes_hi=[row(f, "hi") for f in s["impact"]["facts"]],
                           moved=[dict(x, title_hi=S.TITLE_HI[x["id"]]) for x in s["impact"]["moved"]])
    for q in s["requirements"]:
        q["sources"] = retrieval.cite(q["sources"])
        q["needs"], q["needs_hi"] = [names.get(u, u) for u in q["unresolved"]], [S.NAME_HI.get(u, u) for u in q["unresolved"]]
        q["title_hi"], q["explanation_hi"] = S.TITLE_HI[q["id"]], S.why_hi(q["explanation"], lambda x: R.reasons(x, "hi"))
    if s["decision"]:
        s["decision"]["cited"] = retrieval.cite(s["decision"]["sources"])
    return r


def call(name: str, args: str) -> str:
    """Entry point for the browser build: only the functions listed here can be reached."""
    fn = {"start": start, "turn": turn, "set_lang": set_lang, "set_consent": set_consent, "set_doc": set_doc, "ask_again": ask_again, "dossier": dossier, "dossier_text": dossier_text,
          "source": source, "about": about}[name]
    return json.dumps(fn(**json.loads(args)), ensure_ascii=False)
