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


# exactly what AJEET's microphone wrote on 26 December 2026 for "Bihar"
@pytest.mark.parametrize("said", ["Don't be hard", "Be hot", "Be harder", "be hard", "bihad", "And I am from Bihad"])
def test_bihar_as_an_english_recogniser_writes_it(said):
    sid = webapi.start("en")["session"]["id"]
    r = webapi.turn(sid, said, source="voice")
    assert r["session"]["pending"] == {"state": "bihar"} and "Bihar" in r["say"]
    r = webapi.turn(sid, "yes", source="voice")
    assert r["session"]["facts"]["state"] == "bihar" and "Which State" not in r["say"]


def test_two_states_in_one_answer_are_asked_about_and_the_same_question_is_never_repeated():
    sid = webapi.start("en")["session"]["id"]
    r = webapi.turn(sid, "And I am from Bihad uttar Pradesh", source="voice")
    assert r["say"] == "I heard two places. Is your shop in Bihar or in Uttar Pradesh?" and not r["session"]["pending"]
    assert [c["en"] for c in r["session"]["choices"][:2]] == ["Bihar", "Uttar Pradesh"]
    assert webapi.turn(sid, "Don't be hard", source="voice")["session"]["pending"] == {"state": "bihar"}
    sid, said = webapi.start("en")["session"]["id"], []
    webapi.turn(sid, "Uttar Pradesh", source="voice")
    for x in ("People", "purple", "people"):
        r = webapi.turn(sid, x, source="voice")
        said.append(r["say"])
        assert len(r["session"]["choices"]) > 10          # every State can be tapped
    assert said[0] != said[1] and "type" in said[1] and r["session"]["misses"] >= 2


def test_after_a_miss_the_microphone_listens_in_the_other_language():
    sid = webapi.start("en")["session"]["id"]
    assert webapi.turn(sid, "people", source="voice")["session"]["ear"] == "hi"
    r = webapi.turn(sid, "बिहार", source="voice")
    assert r["session"]["pending"] == {"state": "bihar"} and r["text"] == "Bihar" and r["session"]["ear"] == "en"


def test_no_with_a_new_state_is_not_dropped():
    sid = webapi.start("en")["session"]["id"]
    webapi.turn(sid, "Uttar Pradesh", source="voice")
    assert webapi.turn(sid, "no, Bihar", source="voice")["session"]["pending"] == {"state": "bihar"}


def test_every_state_is_recognised_and_noise_is_not():
    from app.rules import STATES
    from app.sounds import states_like
    for x in STATES:
        assert states_like(x.split())[0] == x
    for x in ("people", "market", "hello", "seema", "sabun", "good morning", "shoes", "sale nahi", "repair", "medicine", "nothing", "bangladesh"):
        assert states_like(x.split())[0] is None, x


@pytest.mark.parametrize("asked, said, fact", [("turnover_current", "34 lack", 3400000), ("turnover_current", "34 luck rupees", 3400000), ("supply_kind", "good", "goods"), ("supply_kind", "boat", "both")])
def test_short_answers_written_as_other_words(asked, said, fact):
    from app.sounds import repair
    from app.understand import hear
    assert hear(repair(said, asked, False), asked).facts.get(asked) == fact
