"""Sentences exactly as Sarvam wrote them from recordings: half in Hindi letters, half in English ones."""
import pytest

from app import dialog
from app.understand import hear


def test_agreement_and_bill_in_two_scripts():
    h = hear("किराए की है, agreement है, पर registered नहीं है।")
    assert h.agreement_registered is False and not h.no_agreement
    assert hear("किराए की है, agreement है पर register नहीं है।").agreement_registered is False
    assert hear("किराए की है पर agreement नहीं है।").no_agreement


def test_only_milk_and_vegetables():
    assert hear("मैं सिर्फ दूध और सब्ज़ी बेचता हूँ, पटना में।").facts.get("exempt_only") is True


def test_paan_masala_split_by_a_comma():
    assert hear("I have a paan shop selling paan, masala and cigarettes").facts.get("notified_goods") is True


@pytest.mark.parametrize("said", ["शनि।", "0.", "Zero.", "Shunya."])
def test_zero(said):
    assert hear(said, expecting="b2b_monthly_tax").facts["b2b_monthly_tax"] == 0


def test_an_unclear_yes_is_asked_for_in_words_that_are_heard_well():
    sid = dialog.new_session("hi")[0].id
    dialog.turn(sid, "लखनऊ में किराना दुकान है")
    assert "हाँ जी" in dialog.turn(sid, "टेबल")["say"]
