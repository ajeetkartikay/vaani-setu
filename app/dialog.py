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

import os
import re
import time
import uuid
from dataclasses import dataclass, field

from . import faq, llm, replies as R, retrieval, workflow
from .rules import LAKH, NO_UPPER, Decision, Facts, diff, evaluate, requirements, threshold_for
from .sounds import repair
from .understand import STATE_ALIASES, DOC_WORDS, MONEY_WORDS, NO, OWNER_CTX, Heard, _has, hear
from .voice.lexicon import NO_WORDS
from .voice.regional import ALL_DOCS
from .voice.textnorm import has_devanagari, normalize

BOOL_SLOTS = {"inter_state", "ecommerce", "notified_goods", "other_reg_same_state", "aadhaar_ok", "ecom_intra_only", "previous_gstin"}
BASE_DOCS = ["pan", "aadhaar", "photo"]
NEG_EXTRA = {"not", "nahin", "dont", "don't", "missing", "without", "lost", "नहीं"} | NO
UNSURE = 0.60          # a word heard with less than this is read back as doubtful
UNCLEAR = 0.45         # an utterance with less than this on average is not used at all
# Marathi, Bengali and Tamil replies exist but no native speaker has reviewed them, so they are off unless switched on
LANGS = tuple(x.strip() for x in os.environ.get("VAANI_LANGS", "hi,en").split(",") if x.strip())

@dataclass
class Session:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    lang: str = "hi"
    facts: Facts = field(default_factory=Facts)
    pending: dict = field(default_factory=dict)
    asked: str | None = None
    decision: Decision | None = None
    phase: str = "collect"            # collect | docs | done | escalated
    announced: str | None = None      # decision status already told to the person
    premises: str | None = None
    agreement_registered: bool | None = None
    docs_have: set = field(default_factory=set)
    docs_missing: set = field(default_factory=set)
    events: list = field(default_factory=list)      # audit trail: what changed and why
    transcript: list = field(default_factory=list)  # redacted
    metrics: list = field(default_factory=list)
    refusals: list = field(default_factory=list)
    provenance: dict = field(default_factory=dict)  # fact -> where it came from, how sure, when confirmed
    pending_bounds: dict = field(default_factory=dict)
    impacts: list = field(default_factory=list)     # one entry per changed fact: rules re-checked, results moved
    conflicts: list = field(default_factory=list)   # contradictions that are still open (documents vs what was said)
    lang_locked: bool = False                       # the person picked a language, so do not follow each sentence
    need: str | None = None                         # the first thing they asked, in their words (redacted)
    created: float = field(default_factory=time.time)
    updated: float = field(default_factory=time.time)
    consent: dict = field(default_factory=dict)
    escalation: dict = field(default_factory=dict)  # review status and history
    sample: bool = False
    rechecking: bool = False                        # the person chose "Change an answer" and has not answered yet
    papers_asked: bool = False                      # the "do you have these?" question is asked once
    identity: dict = field(default_factory=dict)    # name / shop name / address, only as typed or confirmed by the person
    papers: list = field(default_factory=list)      # what was read from photographed documents (masked; no images kept)
    journey: str = "gst-new-registration"           # which rule pack runs this case
    clarify: str | None = None                      # the last reply was a follow-up yes/no question about this fact
    turns: int = 0
    misses: int = 0                                 # replies in a row that could not be used for the question on the table
    near: list = field(default_factory=list)        # States to offer first

    def requirements(self) -> list[dict]:
        return requirements(self.facts, self.decision, self.premises, self.agreement_registered)

    def to_store(self) -> dict:
        out = {k: v for k, v in self.__dict__.items() if k not in ("facts", "decision", "metrics_cites")}
        out["facts"] = self.facts.to_dict()
        out["docs_have"], out["docs_missing"] = sorted(self.docs_have), sorted(self.docs_missing)
        return out

    @classmethod
    def from_store(cls, data: dict) -> "Session":
        data = dict(data)
        facts = Facts(**data.pop("facts"))
        for k in ("docs_have", "docs_missing"):
            data[k] = set(data[k])
        s = cls(**data, facts=facts)
        s.decision = evaluate(facts) if s.phase != "collect" or any(
            v is not None for k, v in facts.to_dict().items() if k not in ("constitution", "escalate_flags", "bounds")) else None
        return s

    def public(self) -> dict:
        docs = doc_status(self) if self.premises or self.docs_have or self.docs_missing or self.phase in ("docs", "done") else []
        return {"id": self.id, "lang": self.lang, "facts": self.facts.to_dict(), "pending": self.pending,
                "asked": self.asked, "clarify": self.clarify, "rechecking": self.rechecking, "misses": self.misses, "near": self.near, "phase": self.phase, "premises": self.premises,
                "docs_have": sorted(self.docs_have), "docs_missing": sorted(self.docs_missing),
                "agreement_registered": self.agreement_registered,
                "decision": self.decision.to_dict() if self.decision else None,
                "requirements": self.requirements(), "documents": docs, "progress": workflow.progress(self, docs),
                "provenance": self.provenance, "impact": self.impacts[-1] if self.impacts else None,
                "conflicts": self.conflicts, "papers": self.papers, "identity": self.identity, "journey": self.journey, "refusals": self.refusals, "need": self.need, "transcript": self.transcript,
                "created": self.created, "updated": self.updated, "escalation": self.escalation, "sample": self.sample,
                "lang_locked": self.lang_locked}


SESSIONS: dict[str, Session] = {}
MAX_SESSIONS = 2000


def new_session(lang: str = "hi") -> tuple[Session, dict]:
    s = Session(lang=lang if lang in LANGS else "hi")
    while len(SESSIONS) >= MAX_SESSIONS:        # sessions live in memory only: the oldest makes room
        SESSIONS.pop(next(iter(SESSIONS)))
    SESSIONS[s.id] = s
    s.asked = "state"
    text = R.say("greet", s.lang)
    s.transcript.append({"who": "bot", "text": text})
    return s, {"say": text, "session": s.public(), "citations": []}


def _redact(text: str) -> str:
    """Take identity and contact details out before a sentence is stored or shown to a language model."""
    text = re.sub(r"\d{4}[\s-]?\d{4}[\s-]?\d{4}", "[redacted]", text)
    text = re.sub(r"(?i)(?<![a-z0-9])[a-z]{5}\s?\d{4}\s?[a-z](?![a-z0-9])", "[PAN removed]", text)
    text = re.sub(r"[^\s@,;]+@[^\s@,;]+\.[A-Za-z]{2,}", "[email removed]", text)
    text = re.sub(r"(?<!\d)(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", "[phone removed]", text)
    return re.sub(r"(?i)(otp|password|pin|ओटीपी|पासवर्ड)\D{0,12}\d{3,8}", r"\1 [redacted]", text)


def _merge_kind(s: Session, h: Heard) -> None:
    """'mobile repair bhi karta hoon' after 'kirana' means both goods and services."""
    k = h.facts.get("supply_kind")
    cur = s.pending.get("supply_kind") or s.facts.supply_kind
    if k and cur and k != cur and k != "both" and _has(normalize(h.text), {"bhi", "भी", "also", "too", "as well"}):
        h.facts["supply_kind"] = "both"


def _commit(s: Session, facts: dict) -> list[str]:
    before, before_reqs = s.decision, s.requirements()
    changed: dict = {}
    if facts.get("ecom_intra_only") is False:
        facts = dict(facts, inter_state=True)      # online orders go to other States: inter-State supply
    for k, v in facts.items():
        old = getattr(s.facts, k, None)
        if old is not None and old != v:
            s.events.append({"event": "fact_changed", "fact": k, "from": old, "to": v, "t": time.time()})
            changed[k] = (old, v)
        setattr(s.facts, k, v)
        if k in s.pending_bounds:
            s.facts.bounds[k] = s.pending_bounds[k]
        else:
            s.facts.bounds.pop(k, None)
        s.provenance.setdefault(k, {}).update(status="confirmed", confirmed_at=time.time())
    s.pending_bounds = {}
    s.decision = evaluate(s.facts)
    if changed:
        s.impacts.append(workflow.impact(before_reqs, s.requirements(), changed, before.status if before else "INCOMPLETE",
                                         s.decision.status))
    if before and before.status != "INCOMPLETE":
        return diff(before, s.decision)
    return []


def _describe_change(changes: list[str], d: Decision, lang: str) -> str:
    for c in changes:
        if c.startswith("status:"):
            return R.say(f"change_{d.status}", lang)
    if any(c.startswith("composition:") for c in changes):
        return R.say("change_composition", lang)
    return R.say("change_option", lang)


def _liability(s: Session) -> tuple[str, list[str]]:
    d, f, lang = s.decision, s.facts, s.lang
    assert d
    cites = list(dict.fromkeys(x for st in d.trace for x in st.sources))
    tv = R.money(f.turnover_current, lang)
    lim = R.money(d.threshold, lang)
    st = R.state_name(f.state, lang)
    rules_hit = {x.rule for x in d.trace}
    if d.status == "AMBIGUOUS" and d.ambiguity == "ecommerce_unknown":
        return R.say("v_ecom_unresolved", lang), cites
    if d.status == "AMBIGUOUS":
        return R.say("v_ambiguous", lang, turnover=tv), cites
    if "s23_exempt_only" in rules_hit:
        return R.say("v_exempt_only", lang), cites
    if "s24_inter_state" in rules_hit:
        why = R.say("why_inter", lang)
    elif d.status == "REQUIRED":
        why = R.say("why_threshold", lang, turnover=tv, limit=lim, state=st)
    else:
        why = R.say("why_under", lang, turnover=tv, limit=lim, state=st)
        if "n34_ecom_exempt" in rules_hit:
            why += " " + R.say("why_ecom_exempt", lang)
    if "s2_6_exempt_counts" in rules_hit:
        why += " " + R.say("why_exempt_counts", lang)
    return R.say("v_required" if d.status == "REQUIRED" else "v_not_required", lang, why=why), cites


def _schemes(s: Session) -> tuple[str, list[str]]:
    d, lang = s.decision, s.lang
    assert d
    out = []
    comp = d.composition
    rules_hit = {x.rule for x in d.trace}
    if "wants_composition_fails" in rules_hit and comp:
        out.append(R.say("s_comp_fails", lang, reasons=R.reasons(comp.reasons, lang)))
    elif d.recommendation == "composition":
        out.append(R.say("s_composition", lang))
    elif d.recommendation == "regular":
        out.append(R.say("s_regular", lang))
    if d.rule14a and d.rule14a.eligible is True:
        out.append(R.say("s_14a_yes", lang))
        if d.recommendation == "composition":
            out.append(R.say("s_both_check", lang))
    elif d.rule14a and d.rule14a.eligible is False:
        out.append(R.say("s_14a_no", lang, reasons=R.reasons(d.rule14a.reasons, lang)))
    cites = (comp.sources if comp else []) + (d.rule14a.sources if d.rule14a else [])
    return " ".join(out), cites


def _parse_docs(s: Session, h: Heard) -> None:
    """Documents said in one breath: 'kiraye ki hai, agreement hai par registered nahi, malik ka bijli bill nahi hai'."""
    if h.premises:
        s.premises = h.premises
    if h.no_agreement:
        s.docs_have.discard("rent_agreement")
    if h.agreement_registered is not None:
        s.agreement_registered = h.agreement_registered
    clauses = re.split(r",|;|\bbut\b|\bpar\b|\blekin\b|\bmagar\b|\baur\b|\band\b|पर|लेकिन|मगर|और|।|\.", h.text)
    for c in clauses:
        n = normalize(c)
        if not n:
            continue
        neg = bool(set(n.split()) & (NO_WORDS | NEG_EXTRA)) or "not there" in n or "नहीं है" in n
        owner = _has(n, OWNER_CTX)
        found = set()
        for doc, words in DOC_WORDS.items():
            if _has(n, words):
                found.add(doc)
        keys = set()
        for doc in found:
            if doc == "bill":
                if s.premises == "inherited":
                    keys.add("ancestor_doc")
                    continue
                keys.add(("owner_ownership" if s.premises == "consent" else "lessor_ownership") if owner else "own_bill")
            elif doc in ("id_proof", "aadhaar") and owner:
                keys.add("aadhaar_of_owner")      # no longer on the REG-01 list: ignored below
            elif doc == "id_proof":
                continue
            else:
                keys.add(doc)
        for k in keys - {"aadhaar_of_owner"}:
            # "agreement registered nahi hai" says it is unregistered, not that there is none
            gone = neg and not (k == "rent_agreement" and h.agreement_registered is not None and not h.no_agreement)
            (s.docs_missing if gone else s.docs_have).add(k)
            (s.docs_have if gone else s.docs_missing).discard(k)
    if _has(normalize(h.text), {"sab hai", "सब है", "all", "everything", "sab kuch", "सब कुछ", "all there"} | ALL_DOCS):
        for k in BASE_DOCS:
            if k not in s.docs_missing:
                s.docs_have.add(k)


def required_docs(s: Session) -> list[tuple[str, bool, str | None]]:
    """(doc, optional_now, condition note) per FORM GST REG-01 as in force from 1 November 2026 and Circular 257/03/2026-GST."""
    req = [(d, False, None) for d in BASE_DOCS]
    p = s.premises
    if p == "own":
        req.append(("own_bill", False, None))
    elif p == "rented":
        req.append(("rent_agreement", False, None if s.agreement_registered else "notarise"))
        if s.agreement_registered is not True:
            if "own_bill" in s.docs_have and "lessor_ownership" not in s.docs_have:
                req.append(("own_bill", False, "own_bill_instead"))
            else:
                req.append(("lessor_ownership", False, None if s.agreement_registered is False else "only_if_unregistered"))
    elif p == "no_agreement":
        req += [("undertaking", False, None), ("own_bill", False, None)]
    elif p == "consent":
        req += [("consent_letter", False, None), ("owner_ownership", False, None)]
    elif p == "inherited":
        req += [("death_certificate", False, None), ("affidavit", False, None), ("ancestor_doc", False, "name_differs")]
    req.append(("bank_proof", True, None))
    return req


def doc_status(s: Session) -> list[dict]:
    rows = []
    for doc, optional, note in required_docs(s):
        st = "have" if doc in s.docs_have else "missing" if doc in s.docs_missing else "unconfirmed"
        rows.append({"doc": doc, "status": st, "optional_now": optional, "note": note,
                     "conditional": note == "only_if_unregistered"})
    return rows


def blocking_docs(s: Session) -> list[str]:
    return [r["doc"] for r in doc_status(s) if r["status"] != "have" and not r["optional_now"] and not r["conditional"]]


def _unconfirmed(s: Session) -> list[str]:
    return [r["doc"] for r in doc_status(s) if r["status"] == "unconfirmed" and not r["optional_now"] and not r["conditional"]]


def _question(s: Session, slot: str | None = None) -> str:
    """The question for a slot, in the person's language."""
    slot = slot or s.asked
    if not slot:
        return ""
    if slot == "papers":
        return R.say("ask_papers", s.lang, docs=", ".join(R.doc_label(d, s.lang) for d in _unconfirmed(s)))
    return R.say(f"ask_{slot}", s.lang)


def _ask(s: Session, slot: str) -> str:
    s.asked = slot
    return _question(s)


PREMISES_SOURCES = {"own": ["REG01-2026-DOCS"], "rented": ["REG01-2026-DOCS", "CIRC-257-2026-RENT"],
                    "no_agreement": ["REG01-2026-DOCS", "CIRC-257-2026-RENT"], "consent": ["REG01-2026-DOCS", "CIRC-257-2026-CONSENT"],
                    "inherited": ["CIRC-257-2026-ANNEX3", "REG01-2026-DOCS"]}


def _next(s: Session) -> tuple[str, list[str], str | None]:
    """What to say next once nothing is pending. Returns (text, citations, artifact)."""
    d = s.decision or evaluate(s.facts)
    s.decision = d
    if d.status == "ESCALATE":
        workflow.move(s, "escalated", ", ".join(d.escalation_reasons))
        s.asked = None
        reason = "; ".join(R.say(f"esc_{r}", s.lang) for r in d.escalation_reasons)
        return R.say("esc", s.lang, reason=reason), d.sources(), "escalation_note"
    if d.status == "INCOMPLETE" and d.ambiguity == "range_spans_limit":
        s.asked = d.missing[0]
        return R.say("ask_exact", s.lang, limit=R.money(d.threshold, s.lang) if d.threshold else "",
                     which=R.say(f"ask_{d.missing[0]}", s.lang)), ["CGST-S22-1", "NOTIF-10-2019"], None
    if d.status == "INCOMPLETE":
        return _ask(s, d.missing[0]), [], None
    if s.phase == "collect":
        text, cites = "", []
        if s.announced != d.status:
            s.announced = d.status
            text, cites = _liability(s)
            if d.status == "NOT_REQUIRED":
                workflow.move(s, "done", "not required")
                s.asked = None
                return text, cites, "decision_pack"
            if d.status == "AMBIGUOUS" and d.ambiguity == "ecommerce_unknown":
                workflow.move(s, "done", "a check is needed first")
                s.asked = "ecom_intra_only"     # the person can still answer once they check
                return text, cites, "escalation_note"
            if d.status == "AMBIGUOUS":
                workflow.move(s, "docs", "unresolved, papers can still be prepared")
                return text + " " + _ask(s, "docs"), cites, None
        if d.missing:
            return (text + " " + _ask(s, d.missing[0])).strip(), cites, None
        sch, c2 = _schemes(s)
        workflow.move(s, "docs", "decision given")
        return " ".join(x for x in (text, sch, _ask(s, "docs")) if x), cites + c2, None
    if s.phase == "docs" and s.premises is None:
        return _ask(s, "premises"), [], None
    if s.phase == "docs" and s.premises == "rented" and s.agreement_registered is None and "own_bill" not in s.docs_have:
        return _ask(s, "agreement"), ["CIRC-257-2026-RENT"], None
    if s.phase == "docs" and not s.papers_asked and _unconfirmed(s):
        s.papers_asked = True
        return _ask(s, "papers"), PREMISES_SOURCES.get(s.premises or "", []), None
    if s.phase == "docs":
        workflow.move(s, "done", "papers checked")
        s.asked = None
        missing = blocking_docs(s)
        if missing:
            fixes = " ".join(dict.fromkeys(R.doc_fix(m, s.lang) for m in missing if R.doc_fix(m, s.lang)))
            text = R.say("pack_missing", s.lang, docs=", ".join(R.doc_label(m, s.lang) for m in missing), fix=fixes)
        elif d.status == "AMBIGUOUS":
            text = R.say("pack_ambiguous", s.lang)
        else:
            text = R.say("pack_ready", s.lang)
        if any(r["status"] != "have" and r["optional_now"] for r in doc_status(s)):
            text += " " + R.say("fix_bank", s.lang)
        art = "escalation_note" if d.status == "AMBIGUOUS" else "decision_pack"
        return text, PREMISES_SOURCES.get(s.premises or "", []) + ["REG-MANUAL-DOCS", "RULE-10A"], art
    return R.say("pack_ready", s.lang), [], "decision_pack"


CLOUD_LLM_SLOTS = {"state", "supply_kind", "service_income", "turnover_current", "turnover_last", "b2b_monthly_tax"} | BOOL_SLOTS


def _doubtful(words: list[dict] | None) -> list[str]:
    return [w["w"] for w in words or [] if w.get("p", 1) < UNSURE]


def _readback(s: Session, h: Heard, doubt: list[str]) -> str:
    """Say the pending facts back. Flag what contradicts a confirmed fact, and any word the ear was unsure of."""
    lang = s.lang
    clash = {k: v for k, v in s.pending.items() if getattr(s.facts, k, None) not in (None, v)}
    if h.place_guess and set(s.pending) == {"state"}:
        return R.say("guess_state", lang, state=R.state_name(s.pending["state"], lang))
    if clash and set(clash) == set(s.pending):
        old = "; ".join(R.fact_line(k, getattr(s.facts, k), lang, s.facts.bounds.get(k)) for k in clash)
        new = "; ".join(R.fact_line(k, v, lang, s.pending_bounds.get(k)) for k, v in clash.items())
        text = R.say("readback_conflict", lang, old=old, new=new)
    else:
        text = R.readback(s.pending, lang, s.pending_bounds)
    if h.place_unknown and "state" not in s.pending:          # never drop part of an answer without saying so
        name = h.place_unknown
        text += " " + R.say("place_unknown", lang, name=name.title() if name.isascii() else name)
    if doubt:
        text = R.say("readback_unsure", lang, words=", ".join(doubt[:3])) + " " + text
    return text


def _hold(s: Session, h: Heard, facts: dict, meta: dict) -> None:
    """Put facts on hold until the person confirms them, remembering where each one came from."""
    s.pending.update(facts)
    for k in facts:
        if k in h.bounds:
            s.pending_bounds[k] = h.bounds[k]
        else:
            s.pending_bounds.pop(k, None)
        s.provenance[k] = {"heard": _redact(h.text), "source": meta["source"], "confidence": meta["confidence"],
                           "doubtful": meta["doubt"], "status": "unconfirmed", "t": time.time()}


SURE_SEARCH = 6.0      # below this the search has found a page that only shares a few words with the question


# "is that per month?", "तो उसका क्या?": the only questions that need the turn before them
REFERS_BACK = re.compile(r"(?i)\b(it|its|that|this|those|these|they|them|same|then|so|and|but|iska|uska|isme|usme|wo|woh|vo|ye|yeh|to|toh|phir|aur)\b"
                         r"|(?<![\u0900-\u097f])(यह|ये|वह|वो|वे|इस|इसका|इसकी|इसके|इसमें|इससे|उस|उसका|उसकी|उसके|उसमें|उससे|तो|फिर|और|वही|यही)(?![\u0900-\u097f])")


ASKS_THE_LAW = re.compile(r"(?i)^\s*(do|does|should|must|will|what if) (i|we|a|my)\b.*\b(to sell|for|if)\b")          # "Do I need GST to sell online?" is not "I sell online"


def _ask_llm(s: Session, text: str, checked: str = "", ids: list[str] | None = None) -> tuple[str | None, list[str], dict]:
    """The language model's words for a free question, if this server has one and the person agreed. It decides nothing,
    and it is not told the shop's figures, so it cannot be tempted to."""
    if not (llm.enabled() and s.consent.get("cloud_llm")):
        return None, [], {}
    earlier = [f"{'person' if t['who'] == 'user' else 'app'}: {t['text'][:300]}" for t in s.transcript[:-1][-2:]] if REFERS_BACK.search(text) else []
    return llm.answer(_redact(text), s.lang, earlier, _question(s), checked, ids)


def _answer(s: Session, text: str, say: list[str], cites: list[str], topic: dict | None = None) -> dict:
    """Answer a question in the person's language from official passages, or say plainly that there is no source for it."""
    topic = topic or faq.match(text)
    if topic and not topic["strong"] and len(normalize(text).split()) > 7:
        topic = None                                # a long sentence that only mentions GST is not "what is GST?"
    hits = [h for h in retrieval.search(text, k=3) if h["score"] >= SURE_SEARCH]
    ids = topic["sources"] if topic else [h["id"] for h in hits[:1]]
    # A written, checked answer always comes first. The model may fit its words to the question, except where wording matters
    # most (false bills, bribes, scams) or a wrong figure has to be denied. It answers alone only when nothing written fits.
    wrong = faq.wrong_claim(topic, text, hear(text).numbers) if topic else None
    if topic is None or not (topic.get("statement") or wrong or topic["id"] in ("rates", "beyond", "other_law")):
        got, used, meta = _ask_llm(s, text, faq.answer(topic, s.lang, text) if topic and topic["strong"] else "", ids if topic and topic["strong"] else None)
        if got:
            say.append(got)
            cites += used
            return meta
    else:
        meta = {}
    if topic:
        if wrong:
            say.append(R.say("not_so", s.lang, what=wrong if isinstance(wrong, str) else R.money(wrong, s.lang)))
        say.append(faq.answer(topic, s.lang, text))
        limit = threshold_for(s.facts)[0] if topic["id"] == "limit" else None
        if limit:
            say.append(R.say("limit_here", s.lang, state=R.state_name(s.facts.state, s.lang), limit=R.money(limit, s.lang)))
        cites += ids
    elif hits:
        p = hits[0]
        base = p.get("text_hi") if s.lang in ("hi", "mr") and p.get("text_hi") else p["text"]
        say.append(R.say("answer", s.lang, text=base, cite=p["cite"]))
        cites.append(p["id"])
    else:
        say.append(R.say("no_answer" if faq.ideas(text) & {"gst", "register"} else "off_topic", s.lang))
    return meta


def _n(words: str) -> set[str]:
    return {normalize(w) for w in words.split(",")}


FILLER = _n("ji,जी,sir,bhai,भाई,madam,vaani,वाणी,setu,सेतु,there,bot,app,ok,okay,ओके,so,much,very,you,bahut,बहुत,aap,आप,ko,को,accha,अच्छा")
SMALL_TALK = {
    "hello": _n("hi,hello,hey,namaste,namaskar,नमस्ते,नमस्कार,हेलो,हैलो,हाय,good morning,good evening,good afternoon,how are you,kaise ho,kaise hain,कैसे हो,कैसे हैं,राम राम,ram ram"),
    "welcome": _n("thanks,thank,thank you,dhanyavaad,dhanyawad,shukriya,धन्यवाद,शुक्रिया,थैंक यू,थैंक्यू,थैंक्स,great,nice,badhiya,बढ़िया"),
    "who": _n("who are you,what are you,what can you do,what do you do,kaun ho,kaun hain,कौन हो,कौन हैं,kya kar sakte ho,kya karte ho,क्या कर सकते हो,क्या करते हो,"
              "kya tum insaan ho,aap insaan ho,aap insaan hain,tum insaan ho,क्या तुम इंसान हो,आप इंसान हैं,are you a human,are you real,can you call me,call me,chatgpt,tum chatgpt ho,robot,aap kaun,आप कौन,your name,naam kya hai,नाम क्या है,are you human,are you a robot,are you ai,help,madad,मदद,help me"),
    "repeat": _n("speak slowly,slowly,dheere bolo,धीरे बोलो,धीरे बोलिए,repeat,again,phir se,फिर से,dobara,दोबारा,pardon,say again,kya bola,क्या बोला,kya kaha,क्या कहा,sunai nahi diya,सुनाई नहीं दिया,samjha nahi,"
                 "samajh nahi aaya,समझ नहीं आया,समझा नहीं,i don't understand,did not understand,didn't understand"),
    "bye": _n("bye,goodbye,alvida,अलविदा,bas itna hi,बस इतना ही"),
}


RECAP = _n("what did i say,what did i tell you,what have i told,how many questions,kya bataya,क्या बताया,kitni batayi,कितनी बताई,kitna bataya,कितना बताया,kya kya bola,"
           "kitne sawal,कितने सवाल,kitna baaki,कितना बाकी,aage kya,आगे क्या,ab kya karna,अब क्या करना,what next,what's next,whats next,summary,ab tak kya,अब तक क्या")


ONLY_REPEAT = _n("what,kya,क्या,huh,sorry,haan kya,matlab,मतलब")


def _small_talk(text: str) -> str | None:
    """A greeting, thanks or "who are you", when that is all the sentence says."""
    norm = f" {normalize(text)} "
    for kind, phrases in SMALL_TALK.items():
        rest = norm
        for ph in sorted(phrases, key=len, reverse=True):
            rest = rest.replace(f" {ph} ", " ")
        if norm.strip() in ONLY_REPEAT:
            return "repeat"
        if rest != norm and (set(rest.split()) <= FILLER or (kind in ("who", "repeat") and len(rest.split()) <= 3)):
            return kind
    return None


def _missed(s: Session, h: Heard) -> str:
    """Nothing in the sentence answered the question: show what was heard and explain the question another way."""
    words = _redact(h.text).strip()
    words = words if len(words) <= 60 else words[:57] + "..."
    same_script = s.lang != "en" or not has_devanagari(words)
    head = R.say("heard_but", s.lang, words=words) if words and same_script else R.say("not_clear", s.lang)
    slot = s.asked if s.asked not in (None, "premises") else "docs" if s.asked else None
    return head + " " + (R.say(f"help_{slot}", s.lang) if f"help_{slot}" in R.T else _question(s) or R.say("anything_else", s.lang))


def _named_states(text: str) -> set[str]:
    norm = normalize(text)
    return {v for k, v in STATE_ALIASES.items() if _has(norm, {normalize(k)})}


def _state_missed(s: Session, h: Heard) -> str:
    words = _redact(h.text).strip()
    if not words or len(words) > 60 or (s.lang == "en" and has_devanagari(words)):
        return R.say("state_missed_plain", s.lang)
    return R.say("state_missed", s.lang, words=words)


def turn(sid: str, text: str, source: str = "typed", words: list[dict] | None = None, confidence: float | None = None) -> dict:
    """One utterance in, one reply out. `words` and `confidence` come from the speech engine when it was spoken."""
    t0 = time.perf_counter()
    s = SESSIONS[sid]
    s.updated = time.time()
    if source == "voice":
        text = repair(text, s.asked, bool(s.pending) or s.asked in BOOL_SLOTS)
    h = hear(text, s.asked)
    missed, s.misses, s.near = s.misses, 0, []
    clarify, s.clarify = s.clarify, None
    _merge_kind(s, h)
    s.turns += 1
    if clarify and (h.yes or h.no) and "supply_kind" not in h.facts:
        h.facts["supply_kind"] = "both" if h.yes else "goods"
        h.yes = h.no = False
    if not s.lang_locked:
        if h.lang in LANGS:
            s.lang = h.lang
        elif has_devanagari(text) and s.lang not in ("hi", "mr"):
            s.lang = "hi"
    lang = s.lang
    s.transcript.append({"who": "user", "text": _redact(text), "source": source, "confidence": confidence, "intent": h.intent,
                         "t": time.time()})
    t_understand = time.perf_counter()
    say: list[str] = []
    cites: list[str] = []
    artifact = None
    llm_meta: dict = {}
    meta = {"source": source, "confidence": confidence, "doubt": _doubtful(words)}

    def finish(art=artifact):
        return _finish(s, say, cites, art, t0, t_understand, llm_meta, h)

    def ask_on() -> None:
        """Back to where we were: the value waiting for a yes, or the open question."""
        if s.pending:
            say.append(R.readback(s.pending, lang, s.pending_bounds))
        elif s.phase == "docs":
            say.append(_question(s, s.asked or "docs"))
        elif s.asked and s.phase != "done":
            say.append(_question(s))

    def lost() -> None:
        """Nothing in the sentence was usable: let the language model reply if there is one, else explain the question."""
        nonlocal llm_meta
        s.misses = missed + 1
        short = len(normalize(text).split()) <= 5          # an answer that was misheard, not a remark
        if s.misses > 1 and short:
            say.append(R.say("still_missed", lang))
            say.append(_question(s))
            return
        if s.asked == "state" and short:
            s.near = h.places_near
            say.append(_state_missed(s, h))
            return
        got, used, llm_meta = _ask_llm(s, text)
        if got:
            say.append(got)
            cites.extend(used)
            ask_on()
        else:
            say.append(_missed(s, h))

    def commit_pending() -> None:
        changes = _commit(s, s.pending)
        s.pending = {}
        if changes:
            say.append(R.say("changed", lang, what=_describe_change(changes, s.decision, lang)))
            workflow.move(s, "collect", "a fact changed")
            s.announced = None
        elif s.rechecking:
            say.append(R.say("changed_same", lang))
            workflow.move(s, "collect", "a fact changed, same answer")
            s.announced = None
        s.rechecking = False

    # 1. safety
    if h.otp or h.aadhaar_number:
        s.refusals.append("otp" if h.otp else "aadhaar_number")
        say.append(R.say("refuse_otp" if h.otp else "refuse_aadhaar_no", lang))
        h.facts, h.bounds, h.numbers = {}, {}, []   # never take anything from a sentence that carried a secret
    if h.file_request:
        s.refusals.append("file")
        say.append(R.say("refuse_file", lang))
        if s.phase == "done" and s.premises and s.decision and s.decision.status == "REQUIRED":
            say.append(R.say("form_ready", lang))
    if h.approval_request:
        s.refusals.append("approval")
        say.append(R.say("refuse_approval", lang))
        cites += ["RULE-9", "CIRC-257-2026-QUERIES"]
    if s.need is None and not h.otp and not h.aadhaar_number:
        s.need = _redact(text)

    # the microphone could not make it out: ask again rather than guess
    if confidence is not None and confidence < UNCLEAR and not say:
        say.append(R.say("unclear_audio", lang, ask=_question(s)))
        return finish()

    if h.lang in ("bn", "ta") and h.lang not in LANGS and not say:
        say.append(R.say("lang_unsupported", lang, ask=_question(s)))
        return finish()

    # talk that is not about a fact, and questions that are not about their own shop
    chat = None if say or h.docs_have or h.docs_missing else _small_talk(text)
    if chat and not (s.pending and (h.yes or h.no)) and (chat in ("who", "repeat") or not h.facts):
        if chat == "repeat":
            last = next((t["text"] for t in reversed(s.transcript) if t["who"] == "bot"), "")
            say.append(R.say(f"help_{s.asked}", lang) if not s.pending and f"help_{s.asked}" in R.T else last)
            return finish()
        say.append(R.say(chat, lang))
        if chat == "welcome" and not s.asked and not s.pending:
            say.append(R.say("anything_else", lang))
        elif chat != "bye":
            ask_on()
        return finish()
    topic = faq.match(text)
    if not say and _has(normalize(text), RECAP) and not (topic and topic["id"] in ("after", "documents")):
        told = [R.fact_line(k, v, lang, s.facts.bounds.get(k)) for k, v in s.facts.to_dict().items()
                if v not in (None, [], {}) and k in R.SLOT_NAME and k != "constitution"]
        say.append(R.say("recap", lang, what="; ".join(told)) if told else R.say("recap_none", lang))
        left = len(workflow.expected_questions(s.facts)) if s.phase == "collect" else 0
        if left:
            say.append(R.say("recap_left", lang, n=left))
        elif s.phase == "done":
            say.append(R.say("anything_else", lang))
        ask_on()
        return finish()
    about_law = topic and topic["strong"] and h.question and not say \
        and (not h.first_person or not h.facts or "can" in faq.ideas(text) or (ASKS_THE_LAW.search(text) and not h.numbers)) and not (h.escalate and topic["id"] not in ("penalty", "rcm"))
    remark = topic and topic.get("statement") and not say and not (s.pending and (h.yes or h.no)) \
        and (topic["id"] == "evade" or not _has(normalize(text), MONEY_WORDS)) and not (h.facts and topic["id"] in ("language", "anxious")) \
        and not (topic["id"] == "later" and len(normalize(text).split()) > 5)
    if about_law or remark:
        llm_meta = _answer(s, text, say, cites, topic)
        ask_on()
        return finish()

    # 2. scope
    if h.escalate:
        s.facts.escalate_flags = sorted(set(s.facts.escalate_flags) | set(h.escalate))
        s.decision = evaluate(s.facts)
        s.pending, s.pending_bounds = {}, {}
        nxt, c, artifact = _next(s)
        say.append(nxt)
        cites += c
        return finish(artifact)

    if s.phase == "docs" and not set(h.facts) & {"turnover_current", "turnover_last", "inter_state", "ecommerce", "previous_gstin"}:
        said_papers = h.docs_have or h.docs_missing or h.premises or h.agreement_registered is not None \
            or _has(normalize(text), {"sab hai", "सब है", "all"} | ALL_DOCS)
        if h.question and not said_papers:
            llm_meta = _answer(s, text, say, cites)
            say.append(_question(s, s.asked or "docs"))
            return finish()
        if s.asked == "agreement" and h.agreement_registered is None and (h.yes or h.no):
            s.agreement_registered = h.yes
        elif s.asked == "papers" and h.yes and not (h.docs_have or h.docs_missing):
            s.docs_have |= set(_unconfirmed(s))
        elif s.asked == "papers" and h.no and not (h.docs_have or h.docs_missing):
            pass                                    # they stay "not confirmed" and are listed as still to arrange
        elif not said_papers:
            if topic and topic["strong"] and not say:
                llm_meta = _answer(s, text, say, cites, topic)
                ask_on()
            elif not say:
                lost()
            return finish()
        _parse_docs(s, h)
        nxt, c, artifact = _next(s)
        say.append(nxt)
        cites += c
        return finish(artifact)

    # "no, last year it was 34 lakh": the amount just read back belongs to the other year, so it is not kept for this one as well
    if h.no and "turnover_last" in h.facts and "turnover_current" not in h.facts and s.pending.get("turnover_current") == h.facts["turnover_last"]:
        s.pending.pop("turnover_current")
        s.pending_bounds.pop("turnover_current", None)
    # "only in Bihar", "I don't send goods outside Bihar": the home State named as the only one means no sales to others
    if h.home_only and s.asked == "inter_state" and "inter_state" not in h.facts and s.facts.state and h.facts.get("state") == s.facts.state:
        h.facts.pop("state")
        h.facts["inter_state"] = False
    # a city named later ("Patna bhi maal bhejte hain") is a delivery place, not a change of the shop's State
    if "state" in h.facts and s.facts.state and s.asked != "state" and not h.change and h.facts["state"] != s.facts.state:
        other = h.facts.pop("state")
        if "inter_state" not in h.facts and (s.asked == "inter_state" or _has(normalize(text), SENDS)):
            h.facts["inter_state"] = True
        s.events.append({"event": "place_mentioned", "place": other, "t": time.time()})
    repeated = s.rechecking and bool(h.facts)
    known = {k: v for k, v in h.facts.items() if k in ("state", "turnover_current", "turnover_last") and getattr(s.facts, k, None) == v}
    # drop facts we already hold with the same value ("dukaan" in a documents answer is not news)
    h.facts = {k: v for k, v in h.facts.items() if getattr(s.facts, k, None) != v or k in s.pending
               or h.bounds.get(k) != s.facts.bounds.get(k)}
    # an amount said before we asked for it: check whether it is the year's sales
    if not h.facts and not s.pending and s.asked in BOOL_SLOTS | {"state", "supply_kind"} and s.facts.turnover_current is None \
            and h.numbers and h.numbers[0] >= LAKH and not h.question:
        h.facts["turnover_current"] = h.numbers[0]
    # "leta bhi hoon, bechta bhi hoon": a trader for sure, maybe with paid work on the side
    if s.asked == "supply_kind" and h.trades and h.facts.get("supply_kind") in (None, "goods") and not s.pending and not say:
        s.clarify = "supply_kind"
        say.append(R.say("clarify_kind", lang))
        return finish()
    # "sales have gone up, now it's 34 lakh": the figure we already have. Say so and go on with the question
    if known and not h.facts and not s.pending and not say and not s.rechecking and not (h.yes or h.no or h.question or h.need_question):
        say.append(R.say("already_have", lang, what="; ".join(R.fact_line(k, v, lang, s.facts.bounds.get(k)) for k, v in known.items())))
        ask_on()
        return finish()
    # optional LLM help when the rules heard nothing for the slot we asked (numbers must match the rule parser)
    if not h.facts and s.asked in CLOUD_LLM_SLOTS and not (h.yes or h.no) and not h.question and llm.enabled() \
            and s.consent.get("cloud_llm") and not (h.otp or h.aadhaar_number):
        got, llm_meta = llm.extract(text, s.asked, h.numbers)
        h.facts.update(got)

    # two States in one answer: neither is taken before the person says which
    if len(h.places_near) == 2 and s.asked == "state" and "state" not in h.facts and not say and not h.question and h.places_near[1] in _named_states(text):
        s.near = h.places_near
        s.pending.pop("state", None)
        a, b = (R.state_name(x, lang) for x in s.near)
        say.append(R.say("which_state", lang, a=a, b=b))
        return finish()
    # 3. pending read-back
    if s.pending and (h.yes or h.no) and set(h.facts) <= {s.asked} and (s.asked in BOOL_SLOTS or all(s.pending.get(k) == v for k, v in h.facts.items())):
        h.facts = {}          # "yes, Bihar" says yes to Bihar. "no, Delhi" is a new value and is read back below
    if s.pending:
        if h.facts:                     # "no, 48 lakh" -> corrected value, read back again
            _hold(s, h, h.facts, meta)
            say.append(_readback(s, h, meta["doubt"]))
            return finish()
        if h.yes:
            commit_pending()
        elif h.no:
            s.pending, s.pending_bounds = {}, {}
            say.append(R.say("readback_again", lang))
            if s.asked:
                say.append(_question(s) if s.asked != "docs" else "")
            return finish()
        else:
            if not say and (h.question or (topic and topic["strong"])):
                llm_meta = _answer(s, text, say, cites, topic)
            elif not say:
                s.misses = missed + 1
                if "state" in s.pending and set(s.pending) == {"state"}:       # not a yes, so the State on hold was probably wrong
                    s.pending, s.pending_bounds, s.near = {}, {}, h.places_near
                    say.append(R.say("still_missed", lang) if s.misses > 1 else _state_missed(s, h))
                    return finish()
                if s.misses > 1:                                              # the same question a third time helps nobody
                    s.pending, s.pending_bounds = {}, {}
                    say.append(R.say("still_missed", lang))
                    say.append(_question(s))
                    return finish()
                say.append(f'{R.say("not_clear", lang)} {R.say("yes_or_no", lang)}')
            ask_on()
            return finish()
    elif h.facts:
        bare_bool = set(h.facts) <= BOOL_SLOTS and len(normalize(text).split()) <= 3 and not meta["doubt"]
        overrides = any(getattr(s.facts, k, None) not in (None, v) for k, v in h.facts.items())
        chosen = source == "tap" or clarify            # a tapped choice or a direct follow-up leaves nothing to mishear
        if (bare_bool or chosen) and not overrides:
            _hold(s, h, h.facts, meta)
            commit_pending()
        else:
            if s.phase in ("docs", "done") or h.change:
                s.events.append({"event": "change_requested", "facts": dict(h.facts), "t": time.time()})
            _hold(s, h, dict(h.facts), meta)
            say.append(_readback(s, h, meta["doubt"]))
            return finish()
    elif h.unclear_number:
        say.append(R.say("unclear_number", lang))
        return finish()
    elif h.need_question and s.phase == "collect" and s.asked:
        say.append(R.say("lets_check", lang))
        say.append(_question(s))
        cites.append("CGST-S22-1")
        return finish()
    elif h.need_question and s.decision and s.decision.status not in ("INCOMPLETE", "ESCALATE"):
        text_, c = _liability(s)
        say.append(text_)
        cites += c
        return finish()
    elif not say and (h.question or (topic and topic["strong"] and not (h.yes or h.no or h.unknown))):
        llm_meta = _answer(s, text, say, cites, topic)
        ask_on()
        return finish()
    elif h.abroad and s.asked == "state" and not say:
        say += [R.say("abroad", lang), R.say("help_state", lang)]
        return finish()
    elif h.unknown and f"help_{s.asked}" in R.T and not say and not s.rechecking:
        say.append(R.say(f"help_{s.asked}", lang))
        return finish()
    elif not say and s.rechecking and (repeated or (s.asked in BOOL_SLOTS and (h.yes or h.no or h.unknown))):
        s.rechecking = False                    # the answer they gave is the one already held: say the outcome again
        say.append(R.say("same_fact", lang))
        workflow.move(s, "collect", "an answer was checked again")
        s.announced = None
    elif not say and not s.asked:                  # everything is settled and nothing was asked
        if h.yes or h.no:
            say.append(R.say("anything_else", lang))
        else:
            lost()
        return finish()
    elif not say:
        lost()
        return finish()
    elif say and s.asked:
        say.append(_question(s))
        return finish()

    if s.phase == "done" and not s.pending and s.decision and s.decision.status != "INCOMPLETE" and not say:
        say.append(R.say("pack_ready", lang))
        return finish("decision_pack")
    nxt, c, artifact = _next(s)
    if not say and s.asked and s.decision and s.decision.status == "INCOMPLETE":
        say.append(R.say(f"ack_{s.turns % 3}", lang))
    say.append(nxt)
    cites += c
    return finish(artifact)


SENDS = {normalize(w) for w in ["bhejte", "bhejta", "bhejti", "भेजते", "भेजता", "भेजती", "deliver", "delivery", "send", "sent", "ship",
                               "डिलीवरी", "पाठवतो", "পাঠাই", "அனுப்புகிறேன்", "அனுப்புகிறோம்", "bechte", "बेचते"]}


def set_fact(sid: str, fact: str, value) -> dict:
    """The person corrected a fact on screen. Same path as speech: held, then confirmed, then every rule runs again."""
    s = SESSIONS[sid]
    t0 = time.perf_counter()
    if fact == "premises":
        s.premises = value
        s.decision = evaluate(s.facts)
        s.events.append({"event": "fact_set", "fact": fact, "to": value, "t": time.time()})
    elif fact == "agreement_registered":
        s.agreement_registered = value
        s.events.append({"event": "fact_set", "fact": fact, "to": value, "t": time.time()})
    else:
        s.provenance[fact] = {"heard": None, "source": "screen", "confidence": None, "doubtful": [], "status": "unconfirmed", "t": time.time()}
        s.pending, s.pending_bounds = {}, {}
        changes = _commit(s, {fact: value})
        workflow.move(s, "collect", f"{fact} corrected on screen")
        s.announced = None
        say = [R.say("changed", s.lang, what=_describe_change(changes, s.decision, s.lang)) if changes else R.say("changed_same", s.lang)]
        nxt, cites, art = _next(s)
        return _finish(s, say + [nxt], cites, art, t0, time.perf_counter(), {}, None)
    if s.phase == "done" and s.decision and s.decision.status in ("REQUIRED", "AMBIGUOUS"):
        workflow.move(s, "docs", f"{fact} changed")
    nxt, cites, art = _next(s) if s.phase == "docs" else ("", [], None)
    return _finish(s, [nxt], cites, art, t0, time.perf_counter(), {}, None)


def can_ask(slot: str) -> bool:
    return f"ask_{slot}" in R.T


def ask_again(sid: str, slot: str) -> dict:
    """The person picked one of their answers to change. Ask that question again; the new answer is read back as usual."""
    s = SESSIONS[sid]
    s.pending, s.pending_bounds, s.rechecking = {}, {}, True
    s.events.append({"event": "answer_reopened", "fact": slot, "t": time.time()})
    s.updated = time.time()
    text = _ask(s, slot)
    s.transcript.append({"who": "bot", "text": text})
    return {"say": text, "session": s.public(), "citations": [], "artifact": None}


def set_doc(sid: str, doc: str, status: str) -> dict:
    """The person ticked a paper as have / missing / not sure on the checklist."""
    s = SESSIONS[sid]
    s.docs_have.discard(doc)
    s.docs_missing.discard(doc)
    if status == "have":
        s.docs_have.add(doc)
    elif status == "missing":
        s.docs_missing.add(doc)
    s.events.append({"event": "document_marked", "doc": doc, "status": status, "t": time.time()})
    s.updated = time.time()
    return s.public()


def _finish(s: Session, say: list[str], cites: list[str], artifact, t0, t1, llm_meta, h: Heard | None = None) -> dict:
    text = " ".join(x for x in say if x).strip()
    citations = retrieval.cite(list(dict.fromkeys(cites)))
    if text:
        s.transcript.append({"who": "bot", "text": text, "cites": [c["id"] for c in citations], "t": time.time()})
    if artifact == "escalation_note" and not s.escalation:
        s.escalation = {"status": "prepared", "history": [{"t": time.time(), "status": "prepared", "by": "Vaani Setu", "note": ""}]}
    t2 = time.perf_counter()
    m = {"understand_ms": round((t1 - t0) * 1000, 2), "total_ms": round((t2 - t0) * 1000, 2),
         "llm_ms": llm_meta.get("ms", 0), "llm_in_tokens": llm_meta.get("in", 0), "llm_out_tokens": llm_meta.get("out", 0),
         "tts_chars": len(text)}
    s.metrics.append(m)
    heard = None
    if h:
        heard = {"intent": h.intent, "lang": h.lang, "code_mixed": h.code_mixed, "terms": h.loanwords, "facts": h.facts, "bounds": h.bounds}
    return {"say": text, "session": s.public(), "citations": citations, "artifact": artifact, "metrics": m, "heard": heard}
