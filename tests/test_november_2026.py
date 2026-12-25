"""The law from 1 November 2026: premises papers (R9), rule 14B (R14) and the substituted REG-01."""
import json
import os

import pytest

from app import dialog, pack
from app.rules import Facts, evaluate, requirements, rulebook

FACTS = ["Lucknow mein kirana dukaan hai, is saal 43 lakh, pichle saal 30 lakh", "haan", "nahi", "nahi", "nahi", "nahi", "shunya", "haan", "nahi", "haan"]


def case(*more):
    s, _ = dialog.new_session("hi")
    for u in [*FACTS, *more]:
        r = dialog.turn(s.id, u)
    return s, r


def needed(s):
    return {d["doc"] for d in dialog.doc_status(s) if not d["optional_now"]} - {"pan", "aadhaar", "photo"}


def test_registered_agreement_is_enough_alone():
    s, _ = case("kiraye ki hai, agreement registered hai, PAN aadhaar photo sab hai")
    assert needed(s) == {"rent_agreement"} and pack.build(s)["ready_to_apply"]


def test_unregistered_agreement_needs_one_landlord_paper_and_no_id():
    s, _ = case("kiraye ki hai, agreement hai par registered nahi, PAN aadhaar photo sab hai")
    assert needed(s) == {"rent_agreement", "lessor_ownership"} and dialog.blocking_docs(s) == ["lessor_ownership"]


def test_own_bill_replaces_the_landlords_paper():
    s, _ = case("kiraye ki hai, agreement hai par registered nahi, mere naam ka bijli bill hai, PAN aadhaar photo sab hai")
    assert needed(s) == {"rent_agreement", "own_bill"} and pack.build(s)["ready_to_apply"]


def test_family_shop_needs_consent_letter_and_no_id():
    s, _ = case("dukaan papa ki hai, sahmati patra hai, unka bijli bill hai, PAN aadhaar photo sab hai")
    assert needed(s) == {"consent_letter", "owner_ownership"}


def test_no_agreement_uses_annexure_v():
    s, _ = case("kiraye ki hai par agreement nahi hai, PAN aadhaar photo sab hai")
    assert needed(s) == {"undertaking", "own_bill"}


def test_no_route_ever_asks_for_a_landlords_id():
    for p in ("own", "rented", "no_agreement", "consent", "inherited"):
        for registered in (True, False, None):
            s = dialog.Session(premises=p, agreement_registered=registered)
            assert not {d for d, _, _ in dialog.required_docs(s)} & {"lessor_id", "owner_id"}


def test_rule_14b_always_goes_to_a_person():
    s, _ = dialog.new_session("hi")
    for u in ["Lucknow mein kirana hai", "haan", "Amazon ke godown mein Maharashtra mein maal rakhte hain", "haan"]:
        r = dialog.turn(s.id, u)
    assert s.decision.status == "ESCALATE" and "rule14b_warehouse" in s.decision.escalation_reasons
    assert r["artifact"] == "escalation_note" and "rule 14B" in pack.build(s)["escalation"]["question_for_the_expert"]
    assert {q["id"]: q["label"] for q in s.requirements()}["R14"] == "UNRESOLVED"


def test_fourteen_rules_each_with_a_known_source():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    known = {p["id"] for p in json.load(open(os.path.join(here, "app/knowledge/sources.json"), encoding="utf-8"))["passages"]}
    rules = rulebook()["rules"]
    assert [r["id"] for r in rules] == [f"R{i}" for i in range(1, 15)]
    assert all(r["sources"] and set(r["sources"]) <= known for r in rules)
    assert len(requirements(Facts(), evaluate(Facts()))) == 14


def test_mock_form_follows_the_new_reg01_and_is_stamped():
    s, _ = case("kiraye ki hai, agreement registered hai, PAN aadhaar photo sab hai")
    m = pack.build(s)["mock_reg01"]
    assert m["watermark"].startswith("MOCK") and "05/2026" in m["form"]
    assert {"4.1", "4.2", "5", "15", "17(c)"} <= {k.split()[0] for k in m["Part B"]}


@pytest.mark.parametrize("said,status", [("38 se 42 lakh ke beech", "INCOMPLETE"), ("30 se 35 lakh ke beech", "NOT_REQUIRED")])
def test_a_range_across_the_limit_is_not_guessed(said, status):
    s, _ = dialog.new_session("hi")
    for u in ["Lucknow mein kirana hai", "haan", said, "haan", "pichle saal 30 lakh", "haan", "nahi", "nahi", "nahi", "nahi"]:
        dialog.turn(s.id, u)
    assert s.decision.status == status
