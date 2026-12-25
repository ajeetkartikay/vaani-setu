"""The way people really talk: the language they picked, questions in any order, words the microphone got wrong."""
import re

import pytest

from app import dialog, faq, llm, retrieval, webapi

DEVANAGARI = re.compile(r"[\u0900-\u097f]")


def talk(lang, *lines):
    r = webapi.start(lang)
    out = []
    for x in lines:
        r = webapi.turn(r["session"]["id"], x)
        out.append(r)
    return out


def test_replies_stay_in_the_picked_language_whatever_is_spoken():
    lines = ["Lucknow mein kirana ki dukaan hai", "हाँ", "GST क्या है?", "चौंतीस लाख", "yes", "what is the penalty", "पाकिस्तान"]
    for r in talk("en", *lines):
        assert not DEVANAGARI.search(r["say"]), r["say"]
        assert r["session"]["lang"] == "en"
    for r in talk("hi", *lines):
        assert DEVANAGARI.search(r["say"]) and r["session"]["lang"] == "hi"


def test_the_whole_conversation_exists_in_both_languages():
    for r in talk("en", "hello", "Bihar", "yes", "both"):
        assert r["say_by"]["en"] == r["say"] and DEVANAGARI.search(r["say_by"]["hi"])


def test_a_loan_is_not_taken_as_sales():
    for lang, line in (("en", "Hi I took clone of 34 lakh"), ("en", "I took a loan of 34 lakh"), ("hi", "लोन लिया है दस लाख का")):
        r = talk(lang, line)[0]
        assert not r["session"]["pending"] and r["session"]["asked"] == "state"
        assert ("loan is not a sale" in r["say"]) or ("लोन बिक्री नहीं" in r["say"])
    asked = talk("hi", "Bihar", "haan", "saamaan", "haan", "लोन लिया है दस लाख का")[-1]
    assert asked["session"]["asked"] == "turnover_current" and not asked["session"]["pending"]


def test_an_amount_said_early_is_checked_not_ignored():
    r = talk("en", "34 lakh")[0]
    assert r["session"]["pending"] == {"turnover_current": 3400000}


def test_a_place_outside_india_is_explained():
    r = talk("en", "पाकिस्तान")[0]
    assert "shops in India" in r["say"] and r["session"]["asked"] == "state"


@pytest.mark.parametrize("line,state", [("maharastra", "maharashtra"), ("bihaar", "bihar"), ("मेरठ", "uttar pradesh"), ("Ludhiana", "punjab"), ("gaya", "bihar")])
def test_states_by_town_or_with_a_slip(line, state):
    assert talk("en", line)[0]["session"]["pending"] == {"state": state}


def test_ho_gaya_is_not_a_town():
    r = talk("hi", "Lucknow", "haan", "saamaan", "haan", "saal ka pachees lakh ho gaya")[-1]
    assert r["session"]["pending"] == {"turnover_current": 2500000}


@pytest.mark.parametrize("line", ["लेते हुए भेजते भी हैं", "लेट भी हूं बेचता भी हूं", "leta bhi hoon bechta bhi hoon"])
def test_buys_and_sells_leads_to_a_clear_follow_up(line):
    r = talk("en", "Bihar", "yes", line)[-1]
    assert r["session"]["clarify"] == "supply_kind" and [c["say"] for c in r["session"]["choices"]] == ["both", "goods"]
    sid = r["session"]["id"]
    assert webapi.turn(sid, "nahi")["session"]["facts"]["supply_kind"] == "goods"


def test_yes_and_no_are_offered_only_for_yes_no_questions():
    r = webapi.start("en")
    seen = set()
    for line in ["", "Bihar", "yes", "both", "yes", "asdf", "2 lakh", "yes", "15 lakh", "yes", "10 lakh", "yes", "no", "no", "no", "no"]:
        if line:
            r = webapi.turn(r["session"]["id"], line)
        s = r["session"]
        yes = any(c["kind"] == "yes" for c in s["choices"])
        assert yes == bool(s["pending"] or s["asked"] in webapi.ASKS_YES_NO), (line, s["asked"])
        seen.add((s["asked"], yes))
    assert {("state", False), ("supply_kind", False), ("inter_state", True)} <= seen


def test_every_choice_is_understood_and_a_tap_needs_no_second_yes():
    for lang in ("en", "hi"):
        for i in range(3):
            sid = talk(lang, "Bihar", "yes")[-1]["session"]["id"]
            c = webapi.choices(dialog.SESSIONS[sid].public())[i]
            r = webapi.turn(sid, c["say"], source="tap")
            assert r["session"]["facts"]["supply_kind"] == c["say"] and not r["session"]["pending"]
    from app.understand import hear
    for c in webapi.choices({"pending": {}, "clarify": None, "asked": "state"}):
        assert hear(c["say"], "state").facts["state"] == c["say"]
    assert [hear(c["say"], "premises").premises for c in webapi.choices({"pending": {}, "clarify": None, "asked": "premises"})] == ["own", "rented", "consent", "no_agreement"]


def test_every_answer_is_in_both_languages_with_real_sources():
    ids = set(retrieval.corpus())
    ideas = set(faq._book()["ideas"])
    for t in faq.topics():
        assert DEVANAGARI.search(t["hi"]) and not DEVANAGARI.search(t["en"]), t["id"]
        assert set(t["sources"]) <= ids and {x for w in t["when"] for x in w.split()} <= ideas, t["id"]
        assert set(re.findall(r"\d+", t["en"])) == set(re.findall(r"\d+", t["hi"])), t["id"]
    for p in retrieval.corpus().values():
        assert isinstance(p, str) or p.get("text_hi"), p["id"]


ASKED = {
    "what_is_gst": ["What is GST?", "GST kya hota hai", "जीएसटी क्या है"],
    "fee": ["how much does it cost to register", "registration ki fees kitni hai", "रजिस्ट्रेशन की फीस कितनी है"],
    "days": ["how many days will it take", "kitne din mein milega", "कितने दिन लगेंगे"],
    "penalty": ["what happens if I don't register", "GST nahi liya to kya hoga", "नहीं लिया तो क्या होगा"],
    "limit": ["what is the limit", "GST ki limit kya hai", "कितनी बिक्री पर जीएसटी लगता है"],
    "composition": ["what is composition scheme", "composition kya hai", "कंपोजीशन क्या है"],
    "documents": ["what documents do I need", "kaun se kagaz chahiye", "कौन से कागज चाहिए"],
    "return": ["when do I file returns", "return kab bharna hai", "रिटर्न कब भरना है"],
    "collect": ["can I charge GST from customers without registration", "ग्राहक से जीएसटी ले सकते हैं क्या"],
    "upi": ["does UPI payment count", "UPI ka paisa count hota hai kya", "यूपीआई का पैसा गिना जाता है क्या"],
    "rates": ["how much GST on soap", "biscuit par kitna GST hai", "साबुन पर कितना जीएसटी है"],
    "other_law": ["how do I get an FSSAI licence", "income tax kitna hai"],
}


@pytest.mark.parametrize("topic", ASKED)
def test_common_questions_are_answered_in_the_picked_language_and_the_question_comes_back(topic):
    t = next(x for x in faq.topics() if x["id"] == topic)
    for q in ASKED[topic]:
        for lang in ("en", "hi"):
            r = talk(lang, q)[0]
            if topic == "rates":
                assert "5%" in r["say"]
            else:
                assert t[lang] in r["say"], (q, r["say"])
            assert r["session"]["asked"] == "state" and not r["session"]["pending"]
            assert [c["id"] for c in r["citations"]][:1] == t["sources"][:1]


def test_what_has_no_source_is_said_plainly():
    for q in ("who won the match yesterday", "tell me a joke", "aaj mausam kaisa hai"):
        r = talk("en", q)[0]
        assert "only help with GST registration" in r["say"] and not r["citations"]
    assert "won't guess" in talk("en", "what is e way bill")[0]["say"]


def test_a_question_does_not_lose_the_answer_waiting_for_a_yes():
    r = talk("en", "Bihar", "what is the penalty?")[-1]
    assert r["session"]["pending"] == {"state": "bihar"} and r["say"].endswith("Correct?")


def test_cooked_food_goes_to_a_person_but_a_question_about_it_does_not():
    assert talk("en", "I have a restaurant in Pune")[0]["session"]["decision"]["status"] == "ESCALATE"
    assert talk("en", "what is the limit for a restaurant?")[0]["session"]["phase"] == "collect"


def test_a_second_guess_of_the_microphone_is_used_when_the_first_means_nothing():
    r = webapi.start("en")
    r = webapi.turn(r["session"]["id"], "be hard", source="voice", others=["be her", "Bihar"])
    assert r["text"] == "Bihar" and r["session"]["pending"] == {"state": "bihar"}


def test_language_model_answers_only_with_consent_and_only_within_the_passages(monkeypatch):
    sent = []
    reply = {"text": "The penalty is ₹10,000 or the tax due, whichever is higher."}
    monkeypatch.setattr(llm, "enabled", lambda: True)
    monkeypatch.setattr(llm, "_chat", lambda system, user, n=0: (sent.append(user) or reply["text"], {}))
    r = webapi.start("en")
    sid = r["session"]["id"]
    webapi.turn(sid, "what is the penalty")
    assert not sent
    webapi.set_consent(sid, True)
    assert webapi.turn(sid, "what is the penalty")["say"].startswith(reply["text"])
    reply["text"] = "The penalty is ₹99,000."
    assert "99,000" not in webapi.turn(sid, "what is the penalty")["say"]
    reply["text"] = "पेनल्टी ₹10,000 है।"
    assert not DEVANAGARI.search(webapi.turn(sid, "what is the penalty")["say"])
    sent.clear()
    webapi.turn(sid, "my otp is 482913 what is the penalty")
    assert not sent


def test_the_rules_screen_is_fully_in_hindi():
    import json
    import os
    with open(os.path.join(os.path.dirname(__file__), "../eval/scenarios.json"), encoding="utf-8") as fh:
        scripts = json.load(fh)["scenarios"]
    for sc in scripts:
        for r in talk("hi", *sc["turns"]):
            for q in r["session"]["requirements"]:
                assert not re.search("[a-z]{3,}", q["explanation_hi"].replace("Annexure", "")), q["explanation_hi"]


def test_change_an_answer_also_works_on_the_server():
    from fastapi.testclient import TestClient

    from app.main import app
    c = TestClient(app)
    sid = talk("en", "Bihar", "yes")[-1]["session"]["id"]
    assert c.post("/api/call/ask_again", json={"sid": sid, "fact": "state"}).status_code == 200
