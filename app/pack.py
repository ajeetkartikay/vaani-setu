"""Regulatory-readiness decision pack: JSON (machine), Markdown (preview) and PDF (to print or hand to a CA).

The pack contains a mock REG-01 summary marked PRACTICE COPY / NOT FILED when the person is ready to apply,
or an escalation note when a human must decide. It never contains an OTP, password, PAN number or Aadhaar
number: those fields say "you enter this yourself on gst.gov.in".
"""
from __future__ import annotations

import datetime as dt
import os
import re

from fpdf import FPDF

from . import replies as R
from .dialog import Session, blocking_docs, doc_status
from .retrieval import cite, corpus

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "fonts")
DISCLAIMER = ("Prepared by Vaani Setu, an assistant that explains official rules. It is not legal advice, it has not filed "
              "anything, and it cannot promise approval: a GST officer decides under rule 9. Never share an OTP or password.")
STATUS_TEXT = {"REQUIRED": "MANDATORY: registration required", "NOT_REQUIRED": "NOT REQUIRED YET (voluntary registration allowed)",
               "AMBIGUOUS": "UNRESOLVED: needs a check or a professional's review", "ESCALATE": "NEEDS A HUMAN: not decided here",
               "INCOMPLETE": "Incomplete: more facts needed"}
REC_TEXT = {"check_ecommerce_dashboard": "Check your seller dashboard for delivery States, then decide",
            "composition": "Composition scheme (1% on turnover, bill of supply, no input tax credit)",
            "regular": "Regular registration", "voluntary_optional": "No registration needed now; voluntary is allowed",
            "regular_or_composition_after_review": "Decide after the professional's review"}


def build(s: Session) -> dict:
    d = s.decision
    f = s.facts
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    kind = "escalation_note" if d and d.status in ("ESCALATE", "AMBIGUOUS") else "decision_pack"
    pack = {
        "kind": kind,
        "id": f"VS-{s.id}",
        "generated_at": now.isoformat(timespec="minutes"),
        "sources_as_of": corpus().get("_as_of"),
        "status": d.status if d else "INCOMPLETE",
        "status_text": STATUS_TEXT.get(d.status if d else "INCOMPLETE"),
        "facts_confirmed": {k: R.SLOT_LABEL[k]["en"].format(v=R.slot_value(k, v, "en")) for k, v in f.to_dict().items()
                            if v not in (None, []) and k in R.SLOT_LABEL},
        "threshold": R.money(d.threshold, "en") if d and d.threshold else None,
        "reasons": [{"rule": st.rule, "finding": st.result, "sources": cite(st.sources)} for st in (d.trace if d else [])],
        "recommendation": REC_TEXT.get(d.recommendation or "", None) if d else None,
        "composition": None, "rule14a": None,
        "documents": [dict(r, label=R.doc_label(r["doc"], "en")) for r in doc_status(s)] if s.premises or s.docs_have else [],
        "premises": s.premises,
        "changes": [e for e in s.events if e["event"] == "fact_changed"],
        "refusals": s.refusals,
        "citations": cite(d.sources()) if d else [],
        "disclaimer": DISCLAIMER,
    }
    if d and d.composition:
        pack["composition"] = {"eligible": d.composition.eligible, "reasons": d.composition.reasons}
    if d and d.rule14a and d.rule14a.eligible is not None:
        pack["rule14a"] = {"eligible": d.rule14a.eligible, "reasons": d.rule14a.reasons}
    missing = [R.doc_label(m, "en") for m in blocking_docs(s)] if pack["documents"] else []
    pack["ready_to_apply"] = bool(d and d.status == "REQUIRED" and not missing and pack["documents"])
    if kind == "decision_pack" and d and d.status == "REQUIRED":
        pack["mock_reg01"] = mock_reg01(s)
        pack["next_steps"] = [
            "Open gst.gov.in > Services > Registration > New Registration yourself.",
            "Part A: enter your PAN, mobile and e-mail; type the OTPs you receive yourself. Never share them.",
            "Part B: fill the fields as in the practice copy below and upload the documents marked 'have'.",
            "Complete Aadhaar authentication when the portal asks." + (" Tick the Rule 14A option." if d.rule14a and d.rule14a.eligible else ""),
            "Track the ARN. The officer may ask for clarification (REG-03); reply within 7 working days (REG-04).",
        ] + (["Arrange first: " + ", ".join(missing) + "."] if missing else [])
    else:
        pack["escalation"] = escalation(s)
    return pack


def mock_reg01(s: Session) -> dict:
    f, d = s.facts, s.decision
    return {
        "watermark": "PRACTICE COPY - NOT FILED - NOT AN APPLICATION",
        "Part A": {"Legal name (as per PAN)": "[you enter]", "PAN": "[you enter on the portal]",
                   "State": R.state_name(f.state, "en"), "Mobile / e-mail": "[you enter; OTPs go to you only]"},
        "Part B": {
            "Constitution of business": "Proprietorship",
            "Option for composition": "Yes" if d and d.recommendation == "composition" else "No",
            "Option for Aadhaar authentication": "Yes" if f.aadhaar_ok else "No (expect physical verification, up to 30 days)",
            "Option under Rule 14A (simplified)": "Yes" if d and d.rule14a and d.rule14a.eligible else "No",
            "Reason to obtain registration": ("Crossing the threshold" if not f.inter_state else "Inter-State supply"),
            "Nature of possession of premises": {"own": "Own", "rented": "Rented", "consent": "Consent"}.get(s.premises or "", "[choose]"),
            "Proof of principal place of business": "; ".join(
                f"{R.doc_label(r['doc'], 'en')} ({r['status'].upper()})" for r in doc_status(s)
                if r["doc"] not in ("pan", "aadhaar", "photo", "bank_proof")) or "[upload]",
            "Status": "READY TO SUBMIT (by you)" if not blocking_docs(s) else "NOT READY TO SUBMIT: " + ", ".join(
                R.doc_label(m, "en") for m in blocking_docs(s)),
            "Aggregate turnover (current FY, estimate)": R.money(f.turnover_current, "en"),
            "Aadhaar / photograph": "[uploaded by you; never shared with this assistant]",
            "Bank account": "[optional now; can be added within 30 days after registration]",
        },
    }


def escalation(s: Session) -> dict:
    d, f = s.decision, s.facts
    reasons = d.escalation_reasons if d else []
    if d and d.status == "AMBIGUOUS":
        reasons = ["ambiguous"]
    return {
        "for": "A chartered accountant, GST practitioner, GST Suvidha Kendra, or the GSTN help desk 1800-103-4786",
        "why_escalated": [R.say(f"esc_{r}", "en") for r in reasons],
        "question_for_the_expert": _question(s),
        "what_we_know": {k: R.slot_value(k, v, "en") for k, v in f.to_dict().items() if v not in (None, []) and k in R.SLOT_LABEL},
        "what_the_rules_engine_found": [st.result for st in (d.trace if d else [])],
        "do_not": "Do not file anything until the expert answers. Do not share OTPs or passwords with anyone.",
    }


def _question(s: Session) -> str:
    d, f = s.decision, s.facts
    if not d:
        return "Please review."
    if d.status == "AMBIGUOUS":
        return (f"Proprietor in {R.state_name(f.state, 'en')} sells goods and also earns {R.money(f.service_income, 'en')} a year from "
                f"services; current-year turnover {R.money(f.turnover_current, 'en')}. Does the Rs 40 lakh goods-only limit "
                "(Notification 10/2019-CT) apply, or the Rs 20 lakh limit? If 20 lakh, which scheme do you advise?")
    if "past_liability" in d.escalation_reasons:
        return (f"Turnover last year was {R.money(f.turnover_last, 'en')}, above the limit, without registration. How should "
                "past tax, interest and late registration be handled before applying?")
    if "previous_gstin" in d.escalation_reasons:
        return (f"Proprietor in {R.state_name(f.state, 'en')}, current-year turnover {R.money(f.turnover_current, 'en')}, says this PAN "
                "had a GSTIN earlier that was cancelled (returns not filed). Should they apply for revocation of the cancellation "
                "(s.30) or for a fresh registration, and what must be cleared first?")
    if "notice" in d.escalation_reasons:
        return "The person has received a notice from the GST department. Please read it with them and advise before anything is filed."
    return "The person's case is outside a sole-proprietor new registration. Please advise on the right route."


# ------------------------------------------------------------------ rendering
def to_markdown(p: dict) -> str:
    L = [f"# Vaani Setu: {'Escalation note' if p['kind'] == 'escalation_note' else 'Regulatory-readiness decision pack'}",
         f"Ref {p['id']} · {p['generated_at']} IST · sources as of {p['sources_as_of']}", "",
         f"**Result: {p['status_text']}**" + (f" (threshold {p['threshold']})" if p.get("threshold") else ""), ""]
    if p.get("recommendation"):
        L += [f"**Recommended:** {p['recommendation']}", ""]
    L += ["## Facts you confirmed"] + [f"- {v}" for k, v in p["facts_confirmed"].items()] + [""]
    if p["changes"]:
        L += ["## Facts you changed"] + [f"- {c['fact']}: {c['from']} → {c['to']}" for c in p["changes"]] + [""]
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
    if p.get("mock_reg01"):
        m = p["mock_reg01"]
        L += [f"## Mock REG-01 ({m['watermark']})"]
        for part in ("Part A", "Part B"):
            L += [f"**{part}**"] + [f"- {k}: {v}" for k, v in m[part].items()]
        L += ["", "## Next steps (you do these yourself)"] + [f"{i + 1}. {x}" for i, x in enumerate(p["next_steps"])] + [""]
    if p.get("escalation"):
        e = p["escalation"]
        L += ["## Escalation", f"**For:** {e['for']}", "**Why:** " + "; ".join(e["why_escalated"]),
              f"**Question for the expert:** {e['question_for_the_expert']}", f"**{e['do_not']}**", ""]
    L += ["## Sources"] + [f"- [{c['cite']}]({c['url']})" + (f" (verify: {c['verify']})" if c.get("verify") else "")
                           for c in p["citations"]]
    L += ["", f"_{p['disclaimer']}_"]
    return "\n".join(L)


def _latin(t: str) -> str:
    return (t.replace("₹", "Rs ").replace("→", "->").replace("’", "'").replace("“", '"').replace("”", '"')
            .replace("–", "-").replace("—", "-"))


def to_pdf(p: dict) -> bytes:
    doc = FPDF()
    doc.set_auto_page_break(True, 15)
    reg, bold = os.path.join(FONT_DIR, "Poppins-Regular.ttf"), os.path.join(FONT_DIR, "Poppins-Bold.ttf")
    fam = "P" if os.path.exists(reg) else "helvetica"
    if fam == "P":
        doc.add_font("P", "", reg)
        doc.add_font("P", "B", bold)
    doc.add_page()
    if p.get("mock_reg01") or p["kind"] == "escalation_note":
        doc.set_font(fam, "B", 44)
        doc.set_text_color(235, 235, 235)
        with doc.rotation(35, 105, 150):
            doc.text(20, 170, "NOT FILED - PRACTICE")
        doc.set_text_color(0, 0, 0)
        doc.set_xy(doc.l_margin, doc.t_margin)
    section = ""
    for line in to_markdown(p).split("\n"):
        line = _latin(line)
        if line.startswith("## "):
            section = line[3:]
        if line.startswith("# "):
            doc.set_font(fam, "B", 15); doc.multi_cell(0, 8, line[2:], new_x="LMARGIN", new_y="NEXT"); continue
        if line.startswith("## "):
            doc.ln(2); doc.set_font(fam, "B", 11.5); doc.multi_cell(0, 7, line[3:], new_x="LMARGIN", new_y="NEXT"); continue
        if not line.strip():
            doc.ln(2); continue
        doc.set_font(fam, "B" if line.startswith("**") else "", 9)
        line = line.replace("**", "")
        if line.startswith("_") and line.endswith("_"):
            line = line[1:-1]
        line = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1: \2" if section == "Sources" else r"[\1]", line)
        doc.multi_cell(0, 5, line, new_x="LMARGIN", new_y="NEXT", align="L")
    return bytes(doc.output())
