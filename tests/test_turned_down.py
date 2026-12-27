"""Naming a thing is not doing it: "I do not sell tobacco" was once taken as a yes. Each line is checked when that question
is on the table, and again when it is said early, before the question was asked."""
import pytest

from app import webapi

FIRST = ["Bihar", "I sell goods", "yes", "34 lakh", "yes", "25 lakh", "yes"]
ASKED = {"inter_state": FIRST, "ecommerce": FIRST + ["no"], "notified_goods": FIRST + ["no", "no"], "previous_gstin": FIRST + ["no", "no", "no"]}
SAID = {
    "notified_goods": {
        False: ["I do not sell tobacco", "I don't sell ice cream or tobacco", "no cigarettes", "not ice cream not tobacco", "I never sell gutka", "pan masala nahi bechta",
                "gutka nahi", "पान मसाला नहीं बेचता", "तंबाकू नहीं", "I stopped selling cigarettes", "ice cream nahi rakhta"],
        True: ["not tobacco only ice cream", "tobacco nahi ice cream haan", "I sell cigarettes", "गुटखा बेचता हूँ", "I don't sell tobacco but I sell ice cream", "ice cream bhi hai"]},
    "ecommerce": {
        False: ["I don't sell on Amazon", "I do not sell online", "not on Amazon", "online nahi bechta", "ऑनलाइन नहीं बेचता", "Meesho pe nahi", "without any website"],
        True: ["not on Amazon but on Meesho", "Amazon nahi Flipkart haan", "I sell on Meesho", "मैं ऑनलाइन बेचता हूँ", "online bhi bechta hoon"]},
    "inter_state": {
        False: ["I do not send goods to other states", "never to other states", "dusre rajya mein nahi", "दूसरे राज्य में नहीं भेजता", "dusre state nahi bhejta"],
        True: ["I send goods to other states", "dusre rajya mein bhejta hoon", "दूसरे राज्य में भेजता हूँ"]},
}


def held(r: dict, slot: str):
    s = r["session"]
    return s["pending"].get(slot, s["facts"][slot])


@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("early", [False, True])
@pytest.mark.parametrize("slot,want,text", [(k, w, x) for k, v in SAID.items() for w, xs in v.items() for x in xs])
def test_named_but_turned_down(slot, want, text, early, lang):
    sid = webapi.start(lang=lang)["session"]["id"]
    for x in FIRST[:3] if early else ASKED[slot]:
        r = webapi.turn(sid=sid, text=x)
    assert early or r["session"]["asked"] == slot
    assert held(webapi.turn(sid=sid, text=text), slot) is want


@pytest.mark.parametrize("slot,text", [
    ("inter_state", "only in Bihar"), ("inter_state", "sirf Bihar mein"), ("inter_state", "I don't send goods outside Bihar"), ("inter_state", "सिर्फ बिहार में"),
    ("inter_state", "I only sell in my state"), ("inter_state", "never"), ("ecommerce", "never"), ("ecommerce", "none of these"), ("notified_goods", "none of these"),
    ("notified_goods", "neither"), ("notified_goods", "koi nahi"), ("previous_gstin", "never had"), ("previous_gstin", "I don't have GST number"), ("previous_gstin", "कभी नहीं")])
def test_short_ways_to_say_no(slot, text):
    sid = webapi.start(lang="en")["session"]["id"]
    for x in ASKED[slot]:
        webapi.turn(sid=sid, text=x)
    assert held(webapi.turn(sid=sid, text=text), slot) is False


def test_another_state_is_still_a_yes():
    for text in ("only to Jharkhand", "not only Bihar Jharkhand also"):
        sid = webapi.start(lang="en")["session"]["id"]
        for x in ASKED["inter_state"]:
            webapi.turn(sid=sid, text=x)
        assert held(webapi.turn(sid=sid, text=text), "inter_state") is not False, text


def test_not_knowing_turns_nothing_down():
    sid = webapi.start(lang="hi")["session"]["id"]
    for x in FIRST[:3]:
        webapi.turn(sid=sid, text=x)
    assert held(webapi.turn(sid=sid, text="pata nahi Meesho bhejta hai"), "ecommerce") is not False
