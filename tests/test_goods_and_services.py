"""Goods, services or both, however it is said. The first case is a real one: spoken into the public demo on 27 December 2026."""
import pytest

from app import webapi

BOTH = [
    "No I still good as well as provide service",
    "No I sell goods as well as provide services",
    "I sell good as well as provide service",
    "I sell goods and provide services",
    "I sell goods and also do repair",
    "I sell goods as well as services",
    "both goods and services",
    "both",
    "good and service",
    "goods with service",
    "no, service also",
    "no, I also provide services",
    "no both",
    "services as well",
    "I provide services too",
    "dono",
    "नहीं दोनों",
    "सामान भी और सर्विस भी",
    "सामान भी बेचता हूँ और सेवा भी देता हूँ",
    "saamaan bhi aur service bhi",
    "goods ke saath service",
    "goods ke saath service bhi deta hoon",
    "सामान के साथ सर्विस",
    "नहीं, सेवा भी देता हूँ",
    "nahi service bhi deta hoon",
    "maal bechta hoon aur repairing bhi karta hoon",
    "मोबाइल बेचता हूँ और रिपेयर भी करता हूँ",
    "सामान और सेवा दोनों",
    "goods plus service",
    "not only goods, services also",
    "sirf saamaan nahi, service bhi",
    "सिर्फ सामान नहीं सेवा भी",
    "I sell mobile phones and repair them",
]
SERVICES = [
    "I provide services not goods",
    "no, only services",
    "no I provide services",
    "nahi, service deta hoon",
    "नहीं, सिर्फ सेवा",
    "सामान नहीं, सेवा देता हूँ",
    "saamaan nahi bechta, service deta hoon",
    "goods nahi service",
    "I don't sell goods, I provide services",
    "no, not goods, services",
]
GOODS = [
    "only goods",
    "goods, no services",
    "sirf saamaan, service nahi",
    "सिर्फ सामान बेचता हूँ",
    "I sell goods only, not services",
    "service nahi deta, saamaan bechta hoon",
    "I don't provide services, only goods",
    "sell good",
]
SAID = [(x, "both") for x in BOTH] + [(x, "services") for x in SERVICES] + [(x, "goods") for x in GOODS]


def kind(r: dict) -> str:
    s = r["session"]
    return s["pending"].get("supply_kind") or s["facts"]["supply_kind"]


@pytest.mark.parametrize("before", [None, "I sell goods", "I provide services"])
@pytest.mark.parametrize("lang", ["en", "hi"])
@pytest.mark.parametrize("text,want", SAID)
def test_what_the_shop_sells(text, want, lang, before):
    sid = webapi.start(lang=lang)["session"]["id"]
    webapi.turn(sid=sid, text="Bihar")
    if before:
        webapi.turn(sid=sid, text=before)
    assert kind(webapi.turn(sid=sid, text=text)) == want


def test_the_reported_conversation():
    sid = webapi.start(lang="en")["session"]["id"]
    for said in ("Bihar", "Hi I am azith and I'm from Bihar"):
        webapi.turn(sid=sid, text=said)
    assert "you sell goods" in webapi.turn(sid=sid, text="I sell good")["say"]
    r = webapi.turn(sid=sid, text="No I still good as well as provide service")
    assert kind(r) == "both" and "services" in r["say"] and "goods" in r["say"]
    assert webapi.turn(sid=sid, text="yes")["session"]["facts"]["supply_kind"] == "both"
