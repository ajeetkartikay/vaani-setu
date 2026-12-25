"""Regulatory-readiness dossier: JSON (machine), Markdown (preview) and PDF (to print or hand to a CA).

The dossier carries every rule result with its inputs and source, where each fact came from, what changed and why, and
either a mock REG-01 marked NOT FILED (item numbers of the form in force from 1 November 2026) or an escalation
note with the exact question for a person. It never contains an OTP, password, PAN number or Aadhaar
number: those fields say "you enter this yourself on gst.gov.in".
"""
from __future__ import annotations

import datetime as dt
import os
import re

from . import replies as R
from .dialog import Session, blocking_docs, doc_status
from .retrieval import cite, corpus
from .rules import rulebook

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "fonts")
DISCLAIMER = ("Prepared by Vaani Setu, an assistant that explains official rules. It is not legal advice, it has not filed "
              "anything, and it cannot promise approval: a GST officer decides under rule 9. Never share an OTP or password.")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
STATUS_TEXT = {"REQUIRED": "MANDATORY: registration required", "NOT_REQUIRED": "NOT REQUIRED YET (voluntary registration allowed)",
               "AMBIGUOUS": "UNRESOLVED: needs a check or a professional's review", "ESCALATE": "NEEDS A HUMAN: not decided here",
               "INCOMPLETE": "Incomplete: more facts needed"}
REC_TEXT = {"check_ecommerce_dashboard": "Check your seller dashboard for delivery States, then decide",
            "composition": "Consider the composition scheme; you may be eligible (1% on turnover, bill of supply, no input tax credit)",
            "regular": "Regular registration", "voluntary_optional": "No registration needed now; voluntary is allowed",
            "regular_or_composition_after_review": "Decide after the professional's review"}


def _when(t: float | None) -> str:
    return dt.datetime.fromtimestamp(t, IST).strftime("%d %b %Y, %H:%M") if t else ""


SOURCE_WORD = {"typed": "typed", "voice": "spoken", "screen": "corrected on screen", "document": "read from a document",
               "profile": "loaded from a business profile"}


def _facts(s: Session) -> list[dict]:
    """Every confirmed fact with where it came from, so a reviewer can trace it."""
    out = []
    for k, v in s.facts.to_dict().items():
        if v in (None, []) or k not in R.SLOT_LABEL:
            continue
        p = s.provenance.get(k, {})
        out.append({"fact": k, "text": R.fact_line(k, v, "en", s.facts.bounds.get(k)), "source": SOURCE_WORD.get(p.get("source"), "typed"),
                    "heard": p.get("heard"), "confidence": p.get("confidence"), "confirmed_at": _when(p.get("confirmed_at"))})
    return out


def build(s: Session) -> dict:
    d = s.decision
    now = dt.datetime.now(IST)
    kind = "escalation_note" if d and d.status in ("ESCALATE", "AMBIGUOUS") else "decision_pack"
    facts = _facts(s)
    reqs = s.requirements()
    show_docs = bool(d and d.status in ("REQUIRED", "AMBIGUOUS") and (s.premises or s.docs_have or s.docs_missing))
    pack = {
        "kind": kind,
        "id": f"VS-{s.id}",
        "generated_at": now.isoformat(timespec="minutes"),
        "sources_as_of": corpus().get("_as_of"),
        "ruleset": {"version": rulebook()["version"], "effective_from": rulebook()["effective_from"]},
        "sample": s.sample,
        "need": s.need,
        "status": d.status if d else "INCOMPLETE",
        "status_text": STATUS_TEXT.get(d.status if d else "INCOMPLETE"),
        "facts_confirmed": {x["fact"]: x["text"] for x in facts},
        "facts": facts,
        "facts_unconfirmed": [R.fact_line(k, v, "en", s.pending_bounds.get(k)) for k, v in s.pending.items() if k in R.SLOT_LABEL],
        "threshold": R.money(d.threshold, "en") if d and d.threshold else None,
        "reasons": [{"rule": st.rule, "finding": st.result, "sources": cite(st.sources)} for st in (d.trace if d else [])],
        "requirements": [dict(r, sources=cite(r["sources"]),
                              unresolved=[R.SLOT_NAME.get(u, u) for u in r["unresolved"]]) for r in reqs],
        "recommendation": REC_TEXT.get(d.recommendation or "", None) if d else None,
        "composition": None, "rule14a": None,
        "documents": [dict(r, label=R.doc_label(r["doc"], "en"), note=R.doc_note(r["note"], "en")) for r in doc_status(s)] if show_docs else [],
        "papers": s.papers,
        "conflicts": s.conflicts,
        "premises": s.premises,
        "changes": [e for e in s.events if e["event"] == "fact_changed"],
        "impacts": s.impacts,
        "refusals": s.refusals,
        "review": s.escalation,
        "citations": cite(list(dict.fromkeys((d.sources() if d else []) + (["REG01-2026-DOCS", "CIRC-257-2026-ANNEX3"] if show_docs else [])))),
        "disclaimer": DISCLAIMER,
    }
    if d and d.composition:
        pack["composition"] = {"eligible": d.composition.eligible, "reasons": d.composition.reasons}
    if d and d.rule14a and d.rule14a.eligible is not None:
        pack["rule14a"] = {"eligible": d.rule14a.eligible, "reasons": d.rule14a.reasons}
    missing = [R.doc_label(m, "en") for m in blocking_docs(s)] if show_docs else []
    open_conflicts = [c for c in s.conflicts if c.get("status") == "open"]
    pack["ready_to_apply"] = bool(d and d.status == "REQUIRED" and not d.missing and not missing and show_docs and s.premises
                                  and not s.pending and not open_conflicts)
    if kind == "decision_pack" and d and d.status == "REQUIRED":
        pack["mock_reg01"] = mock_reg01(s)
        pack["next_steps"] = [
            "Open gst.gov.in > Services > Registration > New Registration yourself.",
            "Part A: enter your PAN, mobile and e-mail; type the OTPs you receive yourself. Never share them.",
            "Part B: fill the items as in the mock form and upload the documents marked HAVE.",
            "Complete Aadhaar authentication when the portal asks." + (" Choose item 4.1 for the Rule 14A route." if d.rule14a and d.rule14a.eligible else ""),
            "Track the ARN. The officer may ask for clarification (REG-03); reply within 7 working days (REG-04).",
            "Add bank details within 30 days of registration. Not doing so is a ground for cancellation.",
        ] + (["Arrange first: " + ", ".join(missing) + "."] if missing else [])
    elif kind == "decision_pack" and d and d.status == "NOT_REQUIRED":
        pack["next_steps"] = [
            "Nothing to file now. Note your total sales every month, including tax-free goods.",
            f"Come back when sales get close to {pack['threshold'] or 'the limit'}, or before you sell to another State or online.",
            "If a buyer insists on a GST bill, you may register voluntarily. Ask a professional what that commits you to.",
        ]
    elif kind == "escalation_note":
        pack["escalation"] = escalation(s)
    return pack


POSSESSION = {"own": "Owned", "rented": "Leased or rented", "no_agreement": "Leased or rented (no agreement: Annexure V undertaking)",
              "consent": "Consent-based", "inherited": "Owned by a deceased ancestor"}


def _reason_to_register(f) -> str:
    if f.inter_state:
        return "Inter-State supply"
    if f.ecommerce:
        return "Supplying through an e-commerce portal (check against the threshold reason on the form)"
    return "Crossing the threshold"


def mock_reg01(s: Session) -> dict:
    """The items of FORM GST REG-01 this conversation can fill. Personal identifiers are never filled in."""
    f, d = s.facts, s.decision
    docs = [r for r in doc_status(s) if r["doc"] not in ("pan", "aadhaar", "photo", "bank_proof")]
    comp = bool(d and d.recommendation == "composition")
    b = {
        "4.1 Option for registration under rule 14A": "Yes, if you choose the simplified route" if d and d.rule14a and d.rule14a.eligible else "No",
        "4.2 Option under rule 14B (e-commerce warehouse in another State)": "No",
        "5 Option for composition": "Yes, if you choose the scheme" if comp else "No",
    }
    if comp:
        b["6.1 Category for composition"] = "Other supplier eligible for composition (trader)"
    b |= {
        "Constitution of business": "Proprietorship",
        "7 Date of commencement of business": "[you enter]",
        "8 Date on which liability to register arose": "[you enter: the day you crossed the limit or began the activity]",
        "15 Reason to obtain registration": _reason_to_register(f),
        "16 Existing registrations": "Yes, enter the number" if f.other_reg_same_state else "None mentioned",
        "17(a) Principal place of business": (s.identity.get("address") or "[you enter the full address with PIN code]"),
        "17(c) Nature of possession of premises": POSSESSION.get(s.premises or "", "[choose]"),
        "17(c) Proof uploaded": "; ".join(f"{R.doc_label(r['doc'], 'en')} ({r['status'].upper()})" for r in docs) or "[upload]",
        "17(d) Nature of business activity": "Retail business",
        "18 Bank accounts": "[Enter this yourself on the GST portal, now or within 30 days after registration]",
        "19 Goods supplied (HSN)": "[you enter the top five goods with HSN codes]",
        "22 Proprietor details": "[you enter; keep PAN, Aadhaar and photograph ready]",
        "27 Aadhaar authentication": "Yes" if f.aadhaar_ok else "No (expect a physical check, up to 30 days)",
        "28 Verification": "[you sign with EVC or DSC]",
        "Status": "READY FOR YOU TO SUBMIT" if not blocking_docs(s) and s.premises else "NOT READY: " + ", ".join(
            [R.doc_label(m, "en") for m in blocking_docs(s)] or ["premises not yet known"]),
    }
    return {
        "watermark": "MOCK - NOT FILED - NOT AN APPLICATION",
        "form": "FORM GST REG-01 as substituted by Notification 05/2026-Central Tax, from 1 November 2026",
        "Part A": {"State": R.state_name(f.state, "en"), "Legal name (as per PAN)": "[you enter]", "PAN": "[Enter this yourself on the GST portal]",
                   "Mobile / e-mail": "[you enter; OTPs go to you only]"},
        "Part B": b,
    }


def escalation(s: Session) -> dict:
    d = s.decision
    reasons = d.escalation_reasons if d else []
    if d and d.status == "AMBIGUOUS":
        reasons = ["ecommerce_unknown" if d.ambiguity == "ecommerce_unknown" else "ambiguous"]
    return {
        "for": "A chartered accountant, GST practitioner, GST Suvidha Kendra, or the GSTN help desk 1800-103-4786",
        "why_escalated": [R.say(f"esc_{r}", "en") for r in reasons],
        "question_for_the_expert": _question(s),
        "what_we_know": {x["fact"]: x["text"] for x in _facts(s)},
        "what_the_rules_engine_found": [st.result for st in (d.trace if d else [])],
        "still_unknown": [f"{r['id']} {r['title']}: {r['explanation']}" for r in s.requirements() if r["label"] == "UNRESOLVED"],
        "do_not": "Do not file anything until the expert answers. Do not share OTPs or passwords with anyone.",
    }


def _question(s: Session) -> str:
    d, f = s.decision, s.facts
    who = f"Proprietor in {R.state_name(f.state, 'en')}" if f.state else "Proprietor"
    sales = f"current-year turnover {R.money(f.turnover_current, 'en')}" if f.turnover_current is not None else "turnover not yet given"
    if not d:
        return "Please review."
    if d.ambiguity == "ecommerce_unknown":
        return (f"{who}, {sales}, sells through an online platform but does not know whether orders are delivered outside the State. "
                "After checking the seller dashboard: does the exemption in Notification 34/2023-CT hold, with an enrolment number, "
                "or is registration compulsory under section 24?")
    if d.status == "AMBIGUOUS":
        return (f"{who} sells goods and also earns {R.money(f.service_income, 'en')} a year from services; {sales}. Does the Rs 40 lakh "
                "goods-only limit (Notification 10/2019-CT) apply, or the Rs 20 lakh limit? If 20 lakh, which scheme do you advise?")
    if "rule14b_warehouse" in d.escalation_reasons:
        return (f"{who}, {sales}, keeps stock in an e-commerce operator's warehouse in another State. Is registration needed in that State "
                "under rule 14B (Notification 05/2026-Central Tax, from 1 November 2026), what does the operator have to provide, and "
                "how does it sit with registration in the home State?")
    if "past_liability" in d.escalation_reasons:
        return (f"Turnover last year was {R.money(f.turnover_last, 'en')}, above the limit, without registration. How should "
                "past tax, interest and late registration be handled before applying?")
    if "previous_gstin" in d.escalation_reasons:
        return (f"{who}, {sales}, says this PAN had, or may have had, a GSTIN earlier. Should they apply for revocation of the "
                "cancellation (s.30) or for a fresh registration, and what must be cleared first?")
    if "notice" in d.escalation_reasons:
        return "The person has received a notice from the GST department. Please read it with them and advise before anything is filed."
    if "cooked_food" in d.escalation_reasons:
        return (f"{who}, {sales}, sells cooked food (restaurant, tea stall or tiffin). Which turnover limit applies, and is the composition "
                "scheme for restaurants the right choice?")
    if "human_request" in d.escalation_reasons:
        return "The person asked to speak to someone. Please go through the facts below with them."
    return "The person's case is outside a sole-proprietor new registration. Please advise on the right route."


# ------------------------------------------------------------------ rendering
LABEL_WORD = {"APPLICABLE": "Applies", "CONDITIONAL": "Conditional", "NOT_APPLICABLE": "Does not apply", "UNRESOLVED": "Unresolved"}
VERIFY_WORD = {"confirmed": "text checked", "to_confirm": "to be confirmed against the official copy"}


def _checked(v: dict) -> str:
    return VERIFY_WORD[v["state"]] + (f" on {v['on']}" if v.get("on") else "")


def to_markdown(p: dict) -> str:
    L = [f"# Vaani Setu: {'Escalation note' if p['kind'] == 'escalation_note' else 'Regulatory-readiness decision pack'}",
         f"Ref {p['id']} · {p['generated_at']} IST · rules {p['ruleset']['version']} · sources as of {p['sources_as_of']}", ""]
    if p.get("sample"):
        L += ["**SAMPLE PROFILE: this is not a real business.**", ""]
    L += [f"**Result: {p['status_text']}**" + (f" (threshold {p['threshold']})" if p.get("threshold") else ""), ""]
    if p.get("recommendation"):
        L += [f"**Recommended:** {p['recommendation']}", ""]
    if p["status"] == "REQUIRED":
        L += [f"**Ready to apply:** {'Yes. You submit it yourself.' if p['ready_to_apply'] else 'Not yet. See the document checklist.'}", ""]
    if p.get("escalation"):
        e = p["escalation"]
        L += ["## Escalation", f"**For:** {e['for']}", "**Why:** " + "; ".join(e["why_escalated"]),
              f"**Question for the expert:** {e['question_for_the_expert']}"]
        rv = p.get("review") or {}
        if rv:
            L.append(f"**Review status:** {rv.get('status', 'prepared')}")
            L += [f"- {_when(x['t'])}: {x['status']} by {x['by']}" + (f". {x['note']}" if x.get("note") else "") for x in rv.get("history", [])]
        L += [f"**{e['do_not']}**", ""]
    L += ["## Facts you confirmed"]
    for x in p["facts"]:
        conf = f", heard with {round(x['confidence'] * 100)}% confidence" if x.get("confidence") is not None else ""
        L.append(f"- {x['text']} ({x['source']}{conf}" + (f", confirmed {x['confirmed_at']})" if x["confirmed_at"] else ")"))
    L.append("")
    if p["facts_unconfirmed"]:
        L += ["## Heard but not confirmed (not used)"] + [f"- {x}" for x in p["facts_unconfirmed"]] + [""]
    if p["changes"]:
        L += ["## Facts you changed, and what moved"]
        for c in p["changes"]:
            L.append(f"- {R.SLOT_NAME.get(c['fact'], c['fact'])}: {R.slot_value(c['fact'], c['from'], 'en')} → {R.slot_value(c['fact'], c['to'], 'en')}")
        for i in p["impacts"]:
            for m in i["moved"]:
                L.append(f"- {m['id']} {m['title']}: {LABEL_WORD[m['from']]} → {LABEL_WORD[m['to']]}. {m['why']}")
        L.append("")
    L += ["## Requirement results"]
    for r in p["requirements"]:
        L.append(f"- {r['id']} {r['title']}: **{LABEL_WORD[r['label']]}.** {r['explanation']}"
                 + (f" Needs: {', '.join(r['unresolved'])}." if r["unresolved"] else "")
                 + "".join(f" [{c['cite']}]({c['url']})" for c in r["sources"][:2]))
    L.append("")
    L += ["## Why (rules applied)"]
    for r in p["reasons"]:
        L.append(f"- {r['finding']}" + "".join(f" [{c['cite']}]({c['url']})" for c in r["sources"]))
    L.append("")
    for k, label in (("composition", "Composition scheme"), ("rule14a", "Simplified registration (Rule 14A)")):
        if p.get(k):
            ok = {True: "eligible", False: "not eligible", None: "not yet known"}[p[k]["eligible"]]
            L += [f"**{label}: {ok}.** " + "; ".join(p[k]["reasons"]), ""]
    if p["documents"]:
        L += ["## Document checklist"] + [
            f"- [{'x' if r['status'] == 'have' else ' '}] {r['label']}: {r['status'].upper()}" + (" (can be added after registration)" if r["optional_now"] else "")
            + (f" ({r['note']})" if r.get("note") else "")
            for r in p["documents"]] + [""]
    if p["papers"]:
        L += ["## Photos you checked (images deleted)"]
        for x in p["papers"]:
            L.append(f"- {x['label']}: {x['summary']}")
            L += [f"- {f['label']}: {f['value']} ({round(f['confidence'] * 100)}% read confidence, {f['status']})" for f in x["fields"]]
        L.append("")
    if p["conflicts"]:
        L += ["## Contradictions"] + [f"- {c['text']} ({c.get('status', 'open')})" for c in p["conflicts"]] + [""]
    if p.get("mock_reg01"):
        m = p["mock_reg01"]
        L += [f"## Mock REG-01 ({m['watermark']})", m["form"]]
        for part in ("Part A", "Part B"):
            L += [f"**{part}**"] + [f"- {k}: {v}" for k, v in m[part].items()]
        L.append("")
    if p.get("next_steps"):
        L += ["## Next steps (you do these yourself)"] + [f"{i + 1}. {x}" for i, x in enumerate(p["next_steps"])] + [""]
    L += ["## Sources"] + [f"- [{c['cite']}]({c['url']})" + (f" ({_checked(c['verification'])})"
                                                             if c.get("verification") else "") for c in p["citations"]]
    L += ["", f"_{p['disclaimer']}_"]
    return "\n".join(L)


def _pdf_text(t: str) -> str:
    return t.replace("→", "to").replace("’", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-").replace("__", "_").replace("--", "-").replace("~~", "~")


INK, MUTED, LINE = (24, 27, 42), (98, 104, 124), (222, 225, 234)
TONE = {"REQUIRED": (180, 35, 24), "NOT_REQUIRED": (6, 118, 71), "AMBIGUOUS": (181, 71, 8), "ESCALATE": (181, 71, 8), "INCOMPLETE": MUTED}


def to_pdf(p: dict) -> bytes:
    from fpdf import FPDF       # imported here: only the server build makes PDF files

    class _Pdf(FPDF):
        ref = ""

        def footer(self):
            self.set_y(-12)
            self.set_font("P", "", 7.5)
            self.set_text_color(*MUTED)
            self.cell(0, 6, f"{self.ref}  |  Not filed. Not legal advice. Never share an OTP.  |  Page {self.page_no()} of {{nb}}", align="C")

    doc = _Pdf()
    doc.ref = p["id"]
    doc.set_auto_page_break(True, 18)
    doc.set_margins(16, 14, 16)
    doc.add_font("P", "", os.path.join(FONT_DIR, "Poppins-Regular.ttf"))
    doc.add_font("P", "B", os.path.join(FONT_DIR, "Poppins-Bold.ttf"))
    doc.add_font("P", "I", os.path.join(FONT_DIR, "Poppins-Regular.ttf"))
    try:
        doc.set_text_shaping(True)      # joins Devanagari letters correctly
    except Exception:  # noqa: BLE001 - without uharfbuzz the text is still readable
        pass
    doc.add_page()
    if p.get("mock_reg01") or p["kind"] == "escalation_note":
        doc.set_font("P", "B", 38)
        doc.set_text_color(240, 240, 244)
        with doc.rotation(35, 105, 150):
            doc.text(18, 175, "MOCK - NOT FILED")
        doc.set_xy(doc.l_margin, doc.t_margin)
    lines = to_markdown(p).split("\n")
    section = ""
    for line in lines:
        line = _pdf_text(line)
        if line.startswith("# "):
            doc.set_text_color(*INK)
            doc.set_font("P", "B", 16)
            doc.multi_cell(0, 9, line[2:], new_x="LMARGIN", new_y="NEXT")
            continue
        if line.startswith("Ref "):
            doc.set_text_color(*MUTED)
            doc.set_font("P", "", 8)
            doc.multi_cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
            continue
        if line.startswith("**Result:"):
            doc.ln(1)
            doc.set_fill_color(*TONE.get(p["status"], MUTED))
            doc.set_text_color(255, 255, 255)
            doc.set_font("P", "B", 11)
            doc.multi_cell(0, 9, "  " + line.replace("**", ""), fill=True, new_x="LMARGIN", new_y="NEXT")
            doc.ln(1)
            continue
        if line.startswith("## "):
            section = line[3:]
            if doc.get_y() > 255:
                doc.add_page()
            doc.ln(2.5)
            doc.set_draw_color(*LINE)
            doc.line(doc.l_margin, doc.get_y(), doc.w - doc.r_margin, doc.get_y())
            doc.ln(1.5)
            doc.set_text_color(*INK)
            doc.set_font("P", "B", 11)
            doc.multi_cell(0, 7, section, new_x="LMARGIN", new_y="NEXT")
            continue
        if not line.strip():
            doc.ln(1.2)
            continue
        if line.startswith("_") and line.endswith("_"):
            line = line[1:-1]
        line = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1: \2" if section == "Sources" else r"[\1]", line)
        line = line.replace("- [x] ", "- ").replace("- [ ] ", "- ")
        doc.set_text_color(*INK)
        doc.set_font("P", "", 9)
        bullet = line.startswith("- ")
        if bullet:
            line = line[2:]
            doc.set_x(doc.l_margin + 2)
            doc.cell(4, 5, "•")
        doc.multi_cell(0, 5, line, new_x="LMARGIN", new_y="NEXT", align="L", markdown=True)
    return bytes(doc.output())
