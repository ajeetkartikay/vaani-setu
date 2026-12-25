"""The way people really talk: the language they picked, questions in any order, words the microphone got wrong."""
import json
import re

import pytest

from app import dialog, faq, llm, retrieval, webapi

AFTER = ["Lucknow mein kirana ki dukaan hai", "yes", "34 lakh", "yes", "30 lakh", "yes", "no"]      # now asked: online platforms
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
    assert "won't guess" in talk("en", "how to save tax with gst")[0]["say"]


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


class Model:
    """Stands in for the language model: returns what we tell it to, and remembers what it was sent."""

    def __init__(self, monkeypatch):
        self.sent, self.text, self.sources = [], "", ["CGST-S122"]
        monkeypatch.setattr(llm, "enabled", lambda: True)
        monkeypatch.setattr(llm, "_chat", self.chat)

    def chat(self, system, user, max_tokens=0):
        self.sent.append(user)
        body = json.dumps({"answer": self.text, "sources": self.sources}) if "field:" not in user else '{"value": null}'
        return body, {"ms": 5}


@pytest.fixture
def model(monkeypatch):
    return Model(monkeypatch)


def test_language_model_answers_only_with_consent_and_only_within_the_passages(model):
    r = webapi.start("en")
    sid = r["session"]["id"]
    model.text = "The penalty is ₹10,000 or the tax due, whichever is higher."
    webapi.turn(sid, "what is the penalty")
    assert not model.sent
    webapi.set_consent(sid, True)
    r = webapi.turn(sid, "what is the penalty")
    assert r["say"].startswith(model.text) and [c["id"] for c in r["citations"]][:1] == ["CGST-S122"]
    assert "<checked_answer>" in model.sent[-1]
    model.text = "The penalty is ₹99,000."
    assert "99,000" not in webapi.turn(sid, "what is the penalty")["say"]
    model.text = "पेनल्टी ₹10,000 है।"
    assert not DEVANAGARI.search(webapi.turn(sid, "what is the penalty")["say"])
    model.sent.clear()
    webapi.turn(sid, "my otp is 482913 what is the penalty")
    assert not model.sent


def test_language_model_never_gives_a_verdict_and_is_not_told_the_figures(model):
    model.sources = ["CIRC-257-2026-FAQ"]
    sid = talk("en", *AFTER)[-1]["session"]["id"]
    webapi.set_consent(sid, True)
    for bad in ("Since your sales are under the limit, you do not need to register yet.", "You must take GST registration.", "There is no need to register."):
        model.text = bad
        assert bad not in webapi.turn(sid, "does my cousin's wedding matter for gst")["say"]
    assert model.sent and not any("34 lakh" in x for x in model.sent)
    model.text = "If yearly sales cross ₹40 lakh, you need to register."
    assert webapi.turn(sid, "does my cousin's wedding matter for gst")["say"].startswith(model.text)
    assert llm._gives_verdict("आपकी ₹34 लाख की बिक्री पर आपको अभी जीएसटी रजिस्ट्रेशन की जरूरत नहीं है।")


def test_a_spoken_question_without_a_question_mark_is_a_question():
    for lang, q, word in (("en", "can my son run the shop", "PAN"), ("hi", "मेरा बेटा दुकान संभाल सकता है क्या", "PAN")):
        r = talk(lang, q)[-1]
        assert word in r["say"] and not r["session"]["facts"].get("supply_kind"), r["say"]


def test_fake_bills_are_refused_and_a_bill_mistake_is_not_an_application_mistake():
    assert "can't help with hiding sales or making false bills" in talk("en", "how do I make fake bills")[-1]["say"]
    assert "don't have a checked official source" in talk("en", "I made a mistake in a bill what now")[-1]["say"]
    assert "7 कामकाजी दिन" not in talk("hi", "बिल में गलती हो गई तो क्या करूँ")[-1]["say"]


def test_earlier_turns_go_to_the_model_only_when_the_question_refers_back(model):
    sid = webapi.start("en")["session"]["id"]
    webapi.set_consent(sid, True)
    model.sources, model.text = [], "I don't have a checked source for that."
    webapi.turn(sid, "how do I make fake bills")
    webapi.turn(sid, "does my cousin's wedding matter for gst")
    assert "<earlier>" not in model.sent[-1]
    webapi.turn(sid, "does that matter for my cousin's wedding")
    assert "<earlier>" in model.sent[-1]


def test_language_model_cannot_soften_a_wrong_claim_or_give_a_figure_without_a_source(model):
    sid = webapi.start("en")["session"]["id"]
    webapi.set_consent(sid, True)
    model.text = "Yes, the limit is ₹1 crore now."
    assert webapi.turn(sid, "the limit is 1 crore now, right?")["say"].startswith("No, ₹1 crore is not right.")
    assert llm._unsupported("Yes, it is ₹1 crore.", "is it 1 crore", "", ["NOTIF-10-2019"])
    assert not llm._unsupported("No, it is not ₹1 crore. It is ₹40 lakh.", "is it 1 crore", "", ["NOTIF-10-2019"])
    assert llm._unsupported("The limit is ₹40 lakh.", "what is it", "", [])


def test_language_model_replies_when_the_rules_understood_nothing_and_changes_no_fact(model):
    model.sources, model.text = [], "That sounds like a hard day. I can help with your GST registration."
    sid = webapi.start("en")["session"]["id"]
    webapi.set_consent(sid, True)
    r = webapi.turn(sid, "blah my goat ate the ledger")
    assert r["say"].startswith(model.text) and r["session"]["asked"] == "state" and r["session"]["facts"]["state"] is None


def test_language_model_stops_at_the_daily_limit(monkeypatch):
    monkeypatch.setenv("LLM_DAILY_CALLS", "2")
    monkeypatch.setattr(llm, "_used", {"day": "", "n": 0})
    assert [llm._within_limit() for _ in range(4)] == [True, True, False, False]


# what the live microphone test on 25 December showed, and questions like them. (said, must be in the reply)


@pytest.mark.parametrize("line,expected", [
    ("रजिस्ट्रेशन हो गया तो क्या होगा", "print the certificate"), ("दिवाली में बिक्री बढ़ गई है अब 34 लाख हो गई है", "this year's sales ₹34 lakh"),
    ("GST registration ki fees 5000 rupaye hai na", "No, ₹5,000 is not right"), ("सुना है GST की लिमिट 1 करोड़ हो गई है", "No, ₹1 crore is not right"),
    ("I heard GST limit is now 1 crore", "No, ₹1 crore is not right"), ("साबुन पर 40% GST है ना", "No, 40% is not right"), ("kya GST band ho gaya hai", "GST has not ended"),
    ("officer ghoos maang raha hai", "Don't pay"), ("fake bill kaise banaye", "can't help with hiding sales"), ("PAN card nahi hai to kya karun", "need a PAN first"),
    ("मेरे पास दुकान के कागज नहीं हैं", "one proof of the shop's address"), ("agar galat jaankari di to kya hoga", "false details"), ("sone par gst kitna hai", "won't guess"),
    ("sharab par gst", "outside GST"), ("AC par gst", "18%"), ("what is reverse charge", "the buyer has to pay it"), ("main ghabra raha hoon", "Don't worry"),
    ("kya tum insaan ho", "I'm Vaani Setu"), ("ab tak maine kya bataya", "shop in Uttar Pradesh"), ("whatsapp par order leta hoon", "your own sales"),
])
def test_anything_said_mid_question_is_answered_and_changes_no_answer(line, expected):
    r = talk("en", *AFTER, line)[-1]
    assert expected in r["say"], r["say"]
    s = r["session"]
    assert s["asked"] == "ecommerce" and not s["pending"] and s["facts"]["ecommerce"] is None and s["facts"]["turnover_current"] == 3400000
    assert "Amazon" in r["say"]                          # the open question comes back
    hindi = talk("hi", *AFTER, line)[-1]["say"]
    assert DEVANAGARI.search(hindi) and "Amazon" in hindi


@pytest.mark.parametrize("line,value", [("nahi hum sirf dukan par hi bechte hain", False), ("हां थोड़ा मीशो पर बेचता हूं", True), ("नहीं चारबाग", False), ("abhi nahi", False)])
def test_a_real_yes_or_no_inside_a_sentence_still_counts(line, value):
    s = talk("en", *AFTER, line)[-1]["session"]
    assert (s["pending"] or s["facts"])["ecommerce"] is value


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
