"""An amount that is turned down in the same breath is not the shop's amount. "Not 34 lakh, 43 lakh" once came out as 77 lakh."""
import pytest

from app import webapi

FIRST = ["Bihar", "I sell goods", "yes"]


def after(lines, text):
    sid = webapi.start(lang="en")["session"]["id"]
    for x in FIRST + lines:
        webapi.turn(sid=sid, text=x)
    return webapi.turn(sid=sid, text=text)["session"]


@pytest.mark.parametrize("before", [[], ["34 lakh"]])
@pytest.mark.parametrize("text,lakh", [
    ("not 34 lakh 43 lakh", 43), ("34 lakh not 43 lakh", 34), ("sales are not 40 lakh it is 38 lakh", 38), ("not 34 it is 38 lakh", 38), ("no not 34 38 lakh", 38),
    ("34 lakh nahi 43 lakh", 43), ("34 nahi 43 lakh", 43), ("40 lakh nahi hai 38 lakh hai", 38), ("34 लाख नहीं 43 लाख", 43), ("चौंतीस लाख नहीं तैंतालीस लाख", 43),
    ("not thirty four lakh forty three lakh", 43)])
def test_the_amount_that_was_not_turned_down(text, lakh, before):
    assert after(before, text)["pending"] == {"turnover_current": lakh * 1e5}


@pytest.mark.parametrize("text", ["not 34 lakh", "34 lakh nahi", "34 लाख नहीं"])
def test_only_a_refusal_gives_no_amount(text):
    assert "turnover_current" not in after([], text)["pending"] and "turnover_current" not in after(["34 lakh"], text)["pending"]


@pytest.mark.parametrize("text", ["not more than 40 lakh", "40 lakh se zyada nahi", "40 लाख से ज्यादा नहीं"])
def test_not_more_than_is_an_upper_limit(text):
    sid = webapi.start(lang="en")["session"]["id"]
    for x in FIRST:
        webapi.turn(sid=sid, text=x)
    assert "up to ₹40 lakh" in webapi.turn(sid=sid, text=text)["say"]


def test_the_other_year_does_not_keep_the_amount_twice():
    assert after(["34 lakh"], "no last year it was 34 lakh")["pending"] == {"turnover_last": 34e5}
