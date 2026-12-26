"""A State is understood however the microphone spells it, and no ordinary word turns into a State."""
import pytest

from app import webapi
from app.understand import find_place


def places(text, asked=True):
    from app.understand import normalize
    return find_place(normalize(text).split(), asked)


@pytest.mark.parametrize("said, state", [
    ("Behar", "bihar"), ("bihaar", "bihar"), ("bahar", "bihar"), ("बिहार", "bihar"), ("telegana", "telangana"), ("dilli mein", "delhi"), ("lakhnau", "uttar pradesh"),
    ("bombay", "maharashtra"), ("My shop is in Behar and I sell goods", "bihar"), ("meri dukaan patna mein hai aur main kapde bechta hoon", "bihar"),
])
def test_place_names_however_spelled(said, state):
    assert places(said)[0] == state


@pytest.mark.parametrize("said", ["sale nahi hui", "tell me about it", "I sell goods in the market", "chappal", "main bahar maal nahi bhejta", "seema", "my son runs a shop from home", "rampur"])
def test_ordinary_words_are_not_places(said):
    assert places(said)[0] is None


def test_every_part_of_an_answer_is_kept_or_mentioned():
    sid = webapi.start("en")["session"]["id"]
    say = webapi.turn(sid, "My shop is in Behar and I sell Goods")["say"]
    assert "Bihar" in say and "goods" in say
    sid = webapi.start("en")["session"]["id"]
    say = webapi.turn(sid, "my shop is in Jhumritalaiya and I sell clothes")["say"]
    assert "goods" in say and "Jhumritalaiya" in say


def test_a_state_already_given_is_not_asked_again():
    sid = webapi.start("en")["session"]["id"]
    webapi.turn(sid, "My shop is in Behar and I sell Goods")
    assert "Which State" not in webapi.turn(sid, "yes")["say"]
