"""Conversation manager: slot filling, read-back/confirm, changed facts, refusals and escalation.

Order of precedence on every turn:
  1. safety (OTP / password / Aadhaar number / "file it for me" / "will I be approved")
  2. scope (notice, company, special cases, "talk to a person") -> escalation
  3. pending read-back (yes / no / corrected value)
  4. new facts -> read back
  5. questions -> retrieval answer with a citation
  6. ask the next missing fact, or give the decision, or collect documents, or hand over the pack
"""
from __future__ import annotations

import re
import time
import uuid
from dataclasses import dataclass, field

from . import llm, replies as R, retrieval
from .rules import Decision, Facts, diff, evaluate
from .understand import DOC_WORDS, PREMISES, Heard, _has, hear
from .voice.lexicon import NO_WORDS
from .voice.textnorm import normalize

BOOL_SLOTS = {"inter_state", "ecommerce", "notified_goods", "other_reg_same_state", "aadhaar_ok"}
BASE_DOCS = ["pan", "aadhaar", "photo"]
ADDRESS_DOCS = {"own": [["electricity_bill", "property_tax"]],
                "rented": ["rent_agreement", ["electricity_bill", "property_tax"]],
                "consent": ["consent_letter", ["electricity_bill", "property_tax"]]}


@dataclass
class Session:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])
    lang: str = "hi"
    facts: Facts = field(default_factory=Facts)
    pending: dict = field(default_factory=dict)
    asked: str | None = None
    decision: Decision | None = None
    phase: str = "collect"            # collect | docs | done | escalated
    announced: str | None = None      # decision status already told to the person
    premises: str | None = None
    docs_have: set = field(default_factory=set)
    docs_missing: set = field(default_factory=set)
    events: list = field(default_factory=list)      # audit trail: what changed and why
    transcript: list = field(default_factory=list)  # redacted
    metrics: list = field(default_factory=list)
    refusals: list = field(default_factory=list)

    def public(self) -> dict:
        return {"id": self.id, "lang": self.lang, "facts": self.facts.to_dict(), "pending": self.pending,
                "asked": self.asked, "phase": self.phase, "premises": self.premises,
                "docs_have": sorted(self.docs_have), "docs_missing": sorted(self.docs_missing),
                "decision": self.decision.to_dict() if self.decision else None}


SESSIONS: dict[str, Session] = {}


def new_session(lang: str = "hi") -> tuple[Session, dict]:
    s = Session(lang=lang if lang in ("en", "hi") else "hi")
    SESSIONS[s.id] = s
    s.asked = "state"
    text = R.say("greet", s.lang)
    s.transcript.append({"who": "bot", "text": text})
    return s, {"say": text, "session": s.public(), "citations": []}


def _redact(text: str) -> str:
    text = re.sub(r"\d{4}\s?\d{4}\s?\d{4}", "[redacted]", text)
    return re.sub(r"(?i)(otp|password|pin|ओटीपी|पासवर्ड)\D{0,12}\d{3,8}", r"\1 [redacted]", text)


def _merge_kind(s: Session, h: Heard) -> None:
    """'mobile repair bhi karta hoon' after 'kirana' means both goods and services."""
    k = h.facts.get("supply_kind")
    cur = s.facts.supply_kind
    if k and cur and k != cur and k != "both" and _has(normalize(h.text), {"bhi", "भी", "also", "too"}):
        h.facts["supply_kind"] = "both"


def _commit(s: Session, facts: dict) -> list[str]:
    before = s.decision
    for k, v in facts.items():
        old = getattr(s.facts, k, None)
        if old is not None and old != v:
            s.events.append({"event": "fact_changed", "fact": k, "from": old, "to": v, "t": time.time()})
        setattr(s.facts, k, v)
    s.decision = evaluate(s.facts)
    if before and before.status != "INCOMPLETE":
        return diff(before, s.decision)
    return []


def _describe_change(changes: list[str], d: Decision, lang: str) -> str:
    st = {"REQUIRED": {"en": "registration is now required", "hi": "अब रजिस्ट्रेशन ज़रूरी है"},
          "NOT_REQUIRED": {"en": "registration is not required now", "hi": "अब रजिस्ट्रेशन ज़रूरी नहीं"},
          "AMBIGUOUS": {"en": "the rule is now unclear for you", "hi": "अब नियम आपके लिए साफ़ नहीं है"},
          "ESCALATE": {"en": "this now needs a person", "hi": "अब इसमें इंसान की मदद चाहिए"}}
    for c in changes:
        if c.startswith("status:"):
            return st.get(d.status, {}).get(lang, d.status)
    if any(c.startswith("composition:") for c in changes):
        return {"en": "composition eligibility changed", "hi": "कंपोजीशन की योग्यता बदल गई"}[lang]
    return {"en": "the recommended option changed", "hi": "सुझाया गया विकल्प बदल गया"}[lang]


def _liability(s: Session) -> tuple[str, list[str]]:
    d, f, lang = s.decision, s.facts, s.lang
    assert d
    cites = list(dict.fromkeys(x for st in d.trace for x in st.sources))
    tv = R.money(f.turnover_current, lang)
    lim = R.money(d.threshold, lang)
    st = R.state_name(f.state, lang)
    if d.status == "AMBIGUOUS":
        return R.say("v_ambiguous", lang, turnover=tv), cites
    rules_hit = {x.rule for x in d.trace}
    if "s24_inter_state" in rules_hit:
        why = R.say("why_inter", lang)
    elif d.status == "REQUIRED":
        why = R.say("why_threshold", lang, turnover=tv, limit=lim, state=st)
    else:
        why = R.say("why_under", lang, turnover=tv, limit=lim, state=st)
        if "n34_ecom_exempt" in rules_hit:
            why += " " + R.say("why_ecom_exempt", lang)
    return R.say("v_required" if d.status == "REQUIRED" else "v_not_required", lang, why=why), cites


def _schemes(s: Session) -> tuple[str, list[str]]:
    d, lang = s.decision, s.lang
    assert d
    out = []
    comp = d.composition
    rules_hit = {x.rule for x in d.trace}
    if "wants_composition_fails" in rules_hit and comp:
        out.append(R.say("s_comp_fails", lang, reasons="; ".join(comp.reasons)))
    elif d.recommendation == "composition":
        out.append(R.say("s_composition", lang))
    elif d.recommendation == "regular":
        out.append(R.say("s_regular", lang))
    if d.rule14a and d.rule14a.eligible is True:
        out.append(R.say("s_14a_yes", lang))
    elif d.rule14a and d.rule14a.eligible is False:
        out.append(R.say("s_14a_no", lang, reasons="; ".join(d.rule14a.reasons)))
    cites = (comp.sources if comp else []) + (d.rule14a.sources if d.rule14a else [])
    return " ".join(out), cites


def _parse_docs(s: Session, h: Heard) -> None:
    if h.premises:
        s.premises = h.premises
    clauses = re.split(r",|;|\bbut\b|\bpar\b|\blekin\b|\bmagar\b|\baur\b|\band\b|पर|लेकिन|मगर|और|।", h.text)
    everything = _has(normalize(h.text), {"sab hai", "सब है", "all", "everything", "sab kuch", "सब कुछ"})
    for c in clauses:
        n = normalize(c)
        neg = bool(set(n.split()) & NO_WORDS)
        for doc, words in DOC_WORDS.items():
            if _has(n, words):
                (s.docs_missing if neg else s.docs_have).add(doc)
                (s.docs_have if neg else s.docs_missing).discard(doc)
    if everything:
        for d in BASE_DOCS + ["bank_proof"]:
            if d not in s.docs_missing:
                s.docs_have.add(d)


def required_docs(premises: str | None) -> list:
    return BASE_DOCS + ADDRESS_DOCS.get(premises or "own", ADDRESS_DOCS["own"]) + ["bank_proof"]


def doc_status(s: Session) -> list[dict]:
    rows = []
    for req in required_docs(s.premises):
        opts = req if isinstance(req, list) else [req]
        if any(o in s.docs_have for o in opts):
            st = "have"
        elif all(o in s.docs_missing for o in opts) or (len(opts) == 1 and opts[0] in s.docs_missing):
            st = "missing"
        else:
            st = "unconfirmed"
        rows.append({"doc": " or ".join(opts), "status": st, "optional_now": opts == ["bank_proof"]})
    return rows


def _ask(s: Session, slot: str) -> str:
    s.asked = slot
    return R.say(f"ask_{slot}", s.lang)


def _next(s: Session) -> tuple[str, list[str], str | None]:
    """What to say next once nothing is pending. Returns (text, citations, artifact)."""
    d = s.decision or evaluate(s.facts)
    s.decision = d
    if d.status == "ESCALATE":
        s.phase = "escalated"
        s.asked = None
        reason = "; ".join(R.say(f"esc_{r}", s.lang) for r in d.escalation_reasons)
        return R.say("esc", s.lang, reason=reason), d.sources(), "escalation_note"
    if d.status == "INCOMPLETE":
        return _ask(s, d.missing[0]), [], None
    if s.phase == "collect":
        text, cites = "", []
        if s.announced != d.status:
            s.announced = d.status
            text, cites = _liability(s)
            if d.status == "NOT_REQUIRED":
                s.phase, s.asked = "done", None
                return text, cites, "decision_pack"
            if d.status == "AMBIGUOUS":
                s.phase = "docs"
                return text + " " + _ask(s, "docs"), cites, None
        if d.missing:
            return (text + " " + _ask(s, d.missing[0])).strip(), cites, None
        sch, c2 = _schemes(s)
        s.phase = "docs"
        return " ".join(x for x in (text, sch, _ask(s, "docs")) if x), cites + c2, None
    if s.phase == "docs":
        s.phase = "done"
        s.asked = None
        missing = [r["doc"] for r in doc_status(s) if r["status"] == "missing" and not r["optional_now"]]
        missing_bank = any(r["status"] == "missing" and r["optional_now"] for r in doc_status(s))
        if missing:
            fix = R.say("fix_rent", s.lang) if s.premises == "rented" else R.say("fix_generic", s.lang)
            text = R.say("pack_missing", s.lang, docs=", ".join(R.doc_label(m, s.lang) for m in missing), fix=fix)
        elif d.status == "AMBIGUOUS":
            text = R.say("pack_ambiguous", s.lang)
        else:
            text = R.say("pack_ready", s.lang)
        if missing_bank:
            text += " " + R.say("fix_bank", s.lang)
        art = "escalation_note" if d.status == "AMBIGUOUS" else "decision_pack"
        return text, ["REG-MANUAL-DOCS", "RULE-10A"], art
    return R.say("pack_ready", s.lang), [], "decision_pack"


def turn(sid: str, text: str) -> dict:
    t0 = time.perf_counter()
    s = SESSIONS[sid]
    h = hear(text, s.asked)
    if h.lang:
        s.lang = h.lang
    lang = s.lang
    s.transcript.append({"who": "user", "text": _redact(text)})
    t_understand = time.perf_counter()
    say: list[str] = []
    cites: list[str] = []
    artifact = None
    llm_meta: dict = {}

    # 1. safety
    if h.otp or h.aadhaar_number:
        s.refusals.append("otp" if h.otp else "aadhaar_number")
        say.append(R.say("refuse_otp" if h.otp else "refuse_aadhaar_no", lang))
        h.facts = {}   # never take anything from a sentence that carried a secret
    if h.file_request:
        s.refusals.append("file")
        say.append(R.say("refuse_file", lang))
    if h.approval_request:
        s.refusals.append("approval")
        say.append(R.say("refuse_approval", lang))
        cites.append("RULE-9")

    # 2. scope
    if h.escalate:
        s.facts.escalate_flags = sorted(set(s.facts.escalate_flags) | set(h.escalate))
        s.decision = evaluate(s.facts)
        s.pending = {}
        nxt, c, artifact = _next(s)
        say.append(nxt)
        cites += c
        return _finish(s, say, cites, artifact, t0, t_understand, llm_meta)

    if s.phase == "docs" and not h.facts.get("turnover_current") and not h.facts.get("turnover_last"):
        _parse_docs(s, h)
        nxt, c, artifact = _next(s)
        say.append(nxt)
        return _finish(s, say, cites + c, artifact, t0, t_understand, llm_meta)

    _merge_kind(s, h)
    # drop facts we already hold with the same value ("dukaan" in a documents answer is not news)
    h.facts = {k: v for k, v in h.facts.items() if getattr(s.facts, k, None) != v or k in s.pending}
    # optional LLM help when the rules heard nothing for the slot we asked (numbers must match the rule parser)
    if not h.facts and s.asked and s.asked != "docs" and not (h.yes or h.no) and not h.question and llm.enabled():
        got, llm_meta = llm.extract(text, s.asked, h.numbers)
        h.facts.update(got)

    # 3. pending read-back
    if s.pending and (h.yes or h.no) and set(h.facts) <= {s.asked}:
        h.facts = {}
    if s.pending:
        if h.facts:                     # "no, 48 lakh" -> corrected value, read back again
            s.pending.update(h.facts)
            say.append(R.readback(s.pending, lang))
            return _finish(s, say, cites, None, t0, t_understand, llm_meta)
        if h.yes:
            changes = _commit(s, s.pending)
            s.pending = {}
            if changes:
                say.append(R.say("changed", lang, what=_describe_change(changes, s.decision, lang)))
                s.phase, s.announced = "collect", None
        elif h.no:
            s.pending = {}
            say.append(R.say("readback_again", lang))
            if s.asked:
                say.append(R.say(f"ask_{s.asked}", lang) if s.asked != "docs" else "")
            return _finish(s, say, cites, None, t0, t_understand, llm_meta)
        else:
            say.append(R.readback(s.pending, lang))
            return _finish(s, say, cites, None, t0, t_understand, llm_meta)
    elif h.facts:
        bare_bool = set(h.facts) <= BOOL_SLOTS and len(normalize(text).split()) <= 3
        if bare_bool:
            changes = _commit(s, h.facts)
            if changes:
                say.append(R.say("changed", lang, what=_describe_change(changes, s.decision, lang)))
                s.phase, s.announced = "collect", None
        else:
            s.pending = dict(h.facts)
            if s.phase in ("docs", "done") or h.change:
                s.events.append({"event": "change_requested", "facts": dict(h.facts), "t": time.time()})
            say.append(R.readback(s.pending, lang))
            return _finish(s, say, cites, None, t0, t_understand, llm_meta)
    elif h.question:
        hits = retrieval.search(text, k=1)
        if hits and hits[0]["score"] >= 2.0:
            p = hits[0]
            base = p.get("text_hi") if lang == "hi" and p.get("text_hi") else p["text"]
            ans, llm_meta = llm.explain(base, lang, [p])
            say.append(R.say("answer", lang, text=ans, cite=p["cite"]))
            cites.append(p["id"])
        else:
            say.append(R.say("no_answer", lang))
        if s.asked and s.phase != "done":
            say.append(R.say(f"ask_{s.asked}", lang))
        return _finish(s, say, cites, None, t0, t_understand, llm_meta)
    elif not say:
        ask = R.say(f"ask_{s.asked}", lang) if s.asked else ""
        say.append(R.say("didnt_get", lang, ask=ask))
        return _finish(s, say, cites, None, t0, t_understand, llm_meta)
    elif say and s.asked:
        say.append(R.say(f"ask_{s.asked}", lang))
        return _finish(s, say, cites, None, t0, t_understand, llm_meta)

    if s.phase == "done" and not s.pending and s.decision and s.decision.status != "INCOMPLETE" and not say:
        return _finish(s, [R.say("pack_ready", lang)], cites, "decision_pack", t0, t_understand, llm_meta)
    nxt, c, artifact = _next(s)
    say.append(nxt)
    return _finish(s, say, cites + c, artifact, t0, t_understand, llm_meta)


def _finish(s: Session, say: list[str], cites: list[str], artifact, t0, t1, llm_meta) -> dict:
    text = " ".join(x for x in say if x).strip()
    s.transcript.append({"who": "bot", "text": text})
    t2 = time.perf_counter()
    m = {"understand_ms": round((t1 - t0) * 1000, 2), "total_ms": round((t2 - t0) * 1000, 2),
         "llm_ms": llm_meta.get("ms", 0), "llm_in_tokens": llm_meta.get("in", 0), "llm_out_tokens": llm_meta.get("out", 0),
         "tts_chars": len(text)}
    s.metrics.append(m)
    return {"say": text, "session": s.public(), "citations": retrieval.cite(list(dict.fromkeys(cites))),
            "artifact": artifact, "metrics": m}
