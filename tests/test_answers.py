"""Every question the app asks, answered the ways people answer it, and every ending a conversation can have."""
import json
import re

import pytest

from app import dialog, pack, webapi
from app.replies import DOC_LABEL
from app.understand import hear

DEVANAGARI = re.compile(r"[\u0900-\u097f]")
YES = ["yes", "yeah", "yep", "haan", "haan ji", "ji haan", "ji", "हाँ", "हां", "हा", "जी", "जी हाँ", "हाँ जी", "sahi hai", "सही है", "theek hai", "ठीक है", "correct", "right", "ok", "bilkul", "बिल्कुल", "Yes.", "हाँ।", "YES", "yes yes", "that's right"]
NO = ["no", "nope", "nahi", "nahin", "नहीं", "नही", "जी नहीं", "ji nahi", "galat", "गलत", "ग़लत", "wrong", "No.", "नहीं।", "na", "ना", "not correct", "galat hai", "गलत है", "no no"]


def walk(lang, *lines):
    sid = webapi.start(lang)["session"]["id"]
    r = None
    for x in lines:
        r = webapi.turn(sid, x)
    return sid, r


@pytest.mark.parametrize("word", YES)
def test_yes_confirms_what_was_heard(word):
    sid, r = walk("hi", "बिहार", word)
    assert dialog.SESSIONS[sid].facts.state == "bihar", r["say"]


@pytest.mark.parametrize("word", NO)
def test_no_drops_what_was_heard(word):
    sid, r = walk("hi", "बिहार", word)
    assert dialog.SESSIONS[sid].facts.state is None and r["session"]["asked"] == "state", r["say"]


UPTO = ("Bihar", "yes", "goods", "yes", "34 lakh", "yes")


def until(slot, lang="en"):
    """A conversation that has just been asked for `slot`."""
    sid = webapi.start(lang)["session"]["id"]
    answers = {"state": "Bihar", "supply_kind": "goods", "turnover_current": "45 lakh", "turnover_last": "30 lakh", "inter_state": "no", "ecommerce": "no", "notified_goods": "no", "previous_gstin": "no",
               "b2b_monthly_tax": "zero", "aadhaar_ok": "yes", "other_reg_same_state": "no", "sells_exempt": "no", "service_income": "5 lakh", "ecom_intra_only": "yes"}
    if slot == "service_income":
        answers["supply_kind"] = "both"
    if slot == "ecom_intra_only":
        answers["ecommerce"] = "yes"
    for _ in range(40):
        s = dialog.SESSIONS[sid]
        if s.pending:
            webapi.turn(sid, "yes")
        elif s.asked == slot:
            return sid
        elif s.asked in answers:
            webapi.turn(sid, answers[s.asked])
        else:
            return None
    return None


BOOLS = ["inter_state", "ecommerce", "previous_gstin", "aadhaar_ok", "other_reg_same_state"]


@pytest.mark.parametrize("said,value", [("yes", True), ("haan", True), ("हाँ", True), ("जी हाँ", True), ("no", False), ("nahi", False), ("नहीं", False), ("जी नहीं", False)])
@pytest.mark.parametrize("slot", BOOLS)
def test_yes_and_no_answer_the_question_that_was_asked(slot, said, value):
    sid = until(slot)
    assert sid, f"{slot} was never asked"
    webapi.turn(sid, said)
    s = dialog.SESSIONS[sid]
    if s.pending:
        webapi.turn(sid, "yes")
    assert getattr(s.facts, slot) is value


@pytest.mark.parametrize("slot", ["state", "supply_kind", "turnover_current", "turnover_last", "b2b_monthly_tax", "service_income", *BOOLS])
@pytest.mark.parametrize("said", ["I don't know", "pata nahi", "पता नहीं"])
def test_i_dont_know_gets_help_not_a_guess(slot, said):
    sid = until(slot)
    assert sid, f"{slot} was never asked"
    r = webapi.turn(sid, said)
    s = dialog.SESSIONS[sid]
    assert r["say"].strip()
    assert not s.pending or set(s.pending.values()) <= {"unknown"}
    assert getattr(s.facts, slot) in (None, "unknown", False)


@pytest.mark.parametrize("slot", ["state", "supply_kind", "turnover_current", "turnover_last", "b2b_monthly_tax", *BOOLS])
@pytest.mark.parametrize("question", ["What is GST?", "फीस कितनी है?", "How many days?"])
def test_a_question_in_between_brings_the_open_question_back(slot, question):
    sid = until(slot)
    r = webapi.turn(sid, question)
    s = dialog.SESSIONS[sid]
    assert s.asked == slot and not s.pending and r["citations"]


@pytest.mark.parametrize("said,kind", [
    ("goods", "goods"), ("kirana", "goods"), ("किराना", "goods"), ("सामान बेचता हूँ", "goods"), ("saamaan", "goods"), ("kapde", "goods"), ("कपड़े की दुकान", "goods"), ("I sell shoes", "goods"),
    ("medical store", "goods"), ("मिठाई", "goods"), ("books and stationery", "goods"), ("services", "services"), ("सेवा", "services"), ("salon", "services"), ("मोबाइल रिपेयर", "services"),
    ("tailoring", "services"), ("coaching", "services"), ("both", "both"), ("दोनों", "both"), ("dono", "both"), ("kirana aur mobile repair", "both"), ("सामान और सर्विस", "both"),
])
def test_what_the_shop_sells(said, kind):
    assert hear(said, "supply_kind").facts.get("supply_kind") == kind


@pytest.mark.parametrize("said,premises", [
    ("own", "own"), ("my own shop", "own"), ("apni dukaan hai", "own"), ("अपनी दुकान है", "own"), ("rented", "rented"), ("kiraye ki hai", "rented"), ("किराये की है", "rented"), ("किराए पर है", "rented"),
    ("family", "consent"), ("papa ke naam par hai", "consent"), ("पिताजी के नाम पर है", "consent"), ("wife's name", "consent"), ("no agreement", "no_agreement"), ("कोई एग्रीमेंट नहीं", "no_agreement"),
])
def test_whose_the_shop_is(said, premises):
    h = hear(said, "docs")
    assert (h.premises or ("no_agreement" if h.no_agreement else None)) == premises


PAPERS = {"own": {"pan", "aadhaar", "photo", "own_bill", "bank_proof"}, "rented": {"pan", "aadhaar", "photo", "rent_agreement", "bank_proof"},
          "family": {"pan", "aadhaar", "photo", "consent_letter", "owner_ownership", "bank_proof"}, "no agreement": {"pan", "aadhaar", "photo", "undertaking", "own_bill", "bank_proof"}}


@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("premises", PAPERS)
def test_the_list_of_papers_for_each_kind_of_premises(premises, lang):
    sid, _ = walk(lang)
    for x in ("Bihar", "yes", "goods", "yes", "45 lakh", "yes", "30 lakh", "yes"):
        webapi.turn(sid, x)
    s = dialog.SESSIONS[sid]
    for _ in range(12):
        if s.phase == "docs":
            break
        webapi.turn(sid, "yes" if s.pending else "zero" if s.asked == "b2b_monthly_tax" else "yes" if s.asked == "aadhaar_ok" else "no")
    assert s.phase == "docs"
    r = webapi.turn(sid, premises)
    docs = {d["doc"] for d in r["session"]["documents"]}
    assert PAPERS[premises] <= docs
    assert all(d["label_en"] and DEVANAGARI.search(d["label_hi"]) for d in r["session"]["documents"])


SHOPS = {   # name: (answers before the end, status)
    "small": ({"turnover_current": "12 lakh"}, "NOT_REQUIRED"), "big": ({}, "REQUIRED"), "other States": ({"turnover_current": "5 lakh", "inter_state": "yes"}, "REQUIRED"),
    "salon": ({"supply_kind": "services", "turnover_current": "25 lakh", "turnover_last": "10 lakh"}, "REQUIRED"), "small salon": ({"supply_kind": "services", "turnover_current": "15 lakh", "turnover_last": "10 lakh"}, "NOT_REQUIRED"),
    "mixed": ({"supply_kind": "both", "service_income": "2 lakh", "turnover_current": "30 lakh"}, "AMBIGUOUS"), "old number": ({"previous_gstin": "yes"}, "ESCALATE"),
    "online": ({"turnover_current": "12 lakh", "ecommerce": "yes", "ecom_intra_only": "yes"}, "NOT_REQUIRED"), "online unsure": ({"turnover_current": "12 lakh", "ecommerce": "yes", "ecom_intra_only": "I don't know"}, "AMBIGUOUS"),
}
BASE = {"state": "Bihar", "supply_kind": "goods", "turnover_current": "45 lakh", "turnover_last": "30 lakh", "inter_state": "no", "ecommerce": "no", "notified_goods": "no", "previous_gstin": "no", "b2b_monthly_tax": "zero",
        "aadhaar_ok": "yes", "other_reg_same_state": "no", "sells_exempt": "no", "exempt_only": "no", "service_income": "2 lakh", "ecom_intra_only": "yes", "wants_scheme": "no", "docs": "own", "premises": "own", "agreement": "yes", "papers": "yes"}


def finish(lang, changes):
    sid = webapi.start(lang)["session"]["id"]
    s, says, answers = dialog.SESSIONS[sid], [], BASE | changes
    for _ in range(45):
        if s.phase == "done" or (s.decision and s.decision.status == "ESCALATE"):
            break
        r = webapi.turn(sid, ("yes" if lang == "en" else "हाँ") if s.pending else answers[s.asked])
        says.append(r["say"])
    return s, says


@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("name", SHOPS)
def test_a_whole_conversation_reaches_the_right_end(name, lang):
    changes, status = SHOPS[name]
    s, says = finish(lang, changes)
    assert s.decision.status == status
    for x in says:
        assert bool(DEVANAGARI.search(x)) == (lang == "hi"), x
    assert len(says) < 32


@pytest.mark.parametrize("name", SHOPS)
def test_the_report_of_every_ending_can_be_read_and_printed(name):
    changes, status = SHOPS[name]
    s, _ = finish("hi", changes)
    p = pack.build(s)
    json.dumps(p, ensure_ascii=False, allow_nan=False)
    assert p["status"] == status and p["citations"] and len(p["requirements"]) == 14
    md = pack.to_markdown(p)
    assert "not legal advice" in md and all(c["url"] in md for c in p["citations"][:1])
    pdf = pack.to_pdf(p)
    assert pdf[:5] == b"%PDF-" and len(pdf) > 5000
    if status == "REQUIRED":
        form = p["mock_reg01"]
        assert "NOT FILED" in form["watermark"] and form["Part A"]["PAN"].startswith("[")
        assert "you" in form["Part B"]["28 Verification"]
    else:
        assert "mock_reg01" not in p
    if status in ("ESCALATE", "AMBIGUOUS"):
        assert p["kind"] == "escalation_note" and p["escalation"]["question_for_the_expert"]


@pytest.mark.parametrize("fact,new,status", [
    ("turnover_current", "12 lakh", "NOT_REQUIRED"), ("inter_state", "yes", "REQUIRED"), ("supply_kind", "services", "ESCALATE"), ("state", "Manipur", "ESCALATE"),          # last year was already above the lower limit
    ("turnover_current", "38 lakh", "NOT_REQUIRED"),
])
@pytest.mark.parametrize("lang", ["en", "hi"])
def test_changing_an_answer_at_the_end_works_everything_out_again(fact, new, status, lang):
    s, _ = finish(lang, {})
    assert s.decision.status == "REQUIRED"
    r = webapi.ask_again(s.id, fact)
    assert r["session"]["asked"] == fact
    webapi.turn(s.id, new)
    for _ in range(12):
        if s.pending:
            webapi.turn(s.id, "yes")
        elif s.decision.status == "INCOMPLETE":
            webapi.turn(s.id, BASE[s.asked])
        else:
            break
    assert s.decision.status == status


@pytest.mark.parametrize("line,reason", [
    ("I got a GST notice", "notice"), ("मुझे जीएसटी का नोटिस आया है", "notice"), ("we are a private limited company", "not_proprietor"), ("हमारी पार्टनरशिप फर्म है", "not_proprietor"),
    ("mera restaurant hai", "cooked_food"), ("मेरा ढाबा है", "cooked_food"), ("I want to talk to a person", "human_request"), ("किसी इंसान से बात करनी है", "human_request"), ("I export goods", "casual_or_special"),
])
def test_a_case_for_a_person_is_handed_over_with_a_note(line, reason):
    sid, r = walk("en" if line.isascii() else "hi", line)
    s = dialog.SESSIONS[sid]
    assert s.decision.status == "ESCALATE" and reason in s.facts.escalate_flags
    assert r["artifact"] == "escalation_note" and pack.build(s)["escalation"]["why_escalated"]


@pytest.mark.parametrize("line", ["hi", "hello", "namaste", "नमस्ते", "thank you", "धन्यवाद", "who are you?", "आप कौन हो?", "bye", "repeat", "फिर से", "धीरे बोलो", "help"])
@pytest.mark.parametrize("lang", ["en", "hi"])
def test_small_talk_is_answered_and_nothing_is_written_down(line, lang):
    sid, r = walk(lang, line)
    assert r["say"].strip() and not dialog.SESSIONS[sid].pending
    assert bool(DEVANAGARI.search(r["say"])) == (lang == "hi")


@pytest.mark.parametrize("doc", sorted(DOC_LABEL))
@pytest.mark.parametrize("status", ["have", "missing", "unconfirmed"])
def test_every_paper_can_be_ticked(doc, status):
    sid, _ = walk("en")
    r = webapi.set_doc(sid, doc, status)
    s = dialog.SESSIONS[sid]
    assert (doc in s.docs_have, doc in s.docs_missing) == (status == "have", status == "missing")
    assert r["session"]["id"] == sid
