"""The demo's whole API as plain functions: JSON-ready values in, JSON-ready values out.

The same functions serve two builds. `app.main` wraps them in FastAPI. The public demo runs them inside the visitor's own
browser (Pyodide), so nothing that is typed there reaches a server. Neither build has logic of its own.
"""
from __future__ import annotations

import copy
import json
import os
from functools import lru_cache

from . import dialog, pack, replies as R, retrieval
from .rules import rulebook

FACT_VALUES = {
    "supply_kind": {"goods", "services", "both"}, "premises": {"own", "rented", "no_agreement", "consent", "inherited"},
}


def start(lang: str = "hi") -> dict:
    s, r = dialog.new_session(lang)
    return _finish(r, R.say("greet", "en"))


def turn(sid: str, text: str, source: str = "typed", confidence: float | None = None) -> dict:
    """One line from the person. Replies in Hindi also carry an English caption, made by the same rules and templates."""
    s = dialog.SESSIONS[sid]
    twin = copy.deepcopy(s)
    twin.id, twin.lang, twin.lang_locked, twin.consent = f"{sid}-en", "en", True, {}
    r = dialog.turn(sid, text[:1000], source=source, confidence=confidence)
    if r["session"]["lang"] == "en":
        return _finish(r, None)
    dialog.SESSIONS[twin.id] = twin
    try:
        return _finish(r, dialog.turn(twin.id, text[:1000], source=source, confidence=confidence)["say"])
    finally:
        del dialog.SESSIONS[twin.id]


def set_lang(sid: str, lang: str) -> dict:
    s = dialog.SESSIONS[sid]
    if lang in dialog.LANGS:
        s.lang, s.lang_locked = lang, True
    return _finish({"say": "", "session": s.public(), "citations": [], "artifact": None}, None)


def ask_again(sid: str, fact: str) -> dict:
    s = dialog.SESSIONS[sid]
    if getattr(s.facts, fact, None) is None or not dialog.can_ask(fact):
        raise ValueError("unknown answer")
    return _finish(dialog.ask_again(sid, fact), R.say(f"ask_{fact}", "en") if s.lang != "en" else None)


def set_doc(sid: str, doc: str, status: str) -> dict:
    if doc not in R.DOC_LABEL or status not in ("have", "missing", "unconfirmed"):
        raise ValueError("unknown document or status")
    dialog.set_doc(sid, doc, status)
    return _finish({"say": "", "session": dialog.SESSIONS[sid].public(), "citations": [], "artifact": None}, None)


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


def about() -> dict:
    book = rulebook()
    return {"rules": len(book["rules"]), "ruleset": book["version"], "effective_from": book["effective_from"],
            "sources_as_of": retrieval.corpus()["_as_of"], "languages": list(dialog.LANGS), "demos": demos()}


def _finish(r: dict, caption: str | None) -> dict:
    """Add what the screen needs in both languages, so the client holds no wording about the law."""
    s = r["session"]
    r["say_en"] = caption
    names = R.SLOT_NAME
    s["fact_rows"] = [{"fact": k, "name": names[k], "value": R.slot_value(k, v, "en"), "value_hi": R.slot_value(k, v, "hi"),
                       "can_change": dialog.can_ask(k)}
                      for k, v in s["facts"].items() if v not in (None, []) and k in names]
    s["pending_rows"] = [{"fact": k, "name": names[k], "value": R.slot_value(k, v, "en")} for k, v in s["pending"].items() if k in names]
    for d in s["documents"]:
        d["label_en"], d["label_hi"] = R.doc_label(d["doc"], "en"), R.doc_label(d["doc"], "hi")
        d["note_en"], d["fix_en"] = R.doc_note(d["note"], "en"), R.doc_fix(d["doc"], "en")
    if s["impact"]:
        s["impact"] = dict(s["impact"], changes=[{"name": names.get(f["fact"], f["fact"]), "from": R.slot_value(f["fact"], f["from"], "en"),
                                                 "to": R.slot_value(f["fact"], f["to"], "en")} for f in s["impact"]["facts"]])
    for q in s["requirements"]:
        q["sources"] = retrieval.cite(q["sources"])
        q["needs"] = [names.get(u, u) for u in q["unresolved"]]
    if s["decision"]:
        s["decision"]["cited"] = retrieval.cite(s["decision"]["sources"])
    return r


def call(name: str, args: str) -> str:
    """Entry point for the browser build: only the functions listed here can be reached."""
    fn = {"start": start, "turn": turn, "set_lang": set_lang, "set_doc": set_doc, "ask_again": ask_again, "dossier": dossier, "dossier_text": dossier_text,
          "source": source, "about": about}[name]
    return json.dumps(fn(**json.loads(args)), ensure_ascii=False)
