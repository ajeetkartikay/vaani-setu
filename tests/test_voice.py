"""Speech understanding: Indian numbers, Hindi/Hinglish/English, safety intents."""
import pytest

from app.understand import hear

L = 100_000


@pytest.mark.parametrize("text,slot,value", [
    ("is saal 45 lakh", "turnover_current", 45 * L),
    ("pichle saal saadhe teen lakh", "turnover_last", 3.5 * L),
    ("इस साल डेढ़ करोड़", "turnover_current", 150 * L),
    ("this year 1.2 crore", "turnover_current", 120 * L),
    ("pichle saal 18,00,000 rupees", "turnover_last", 18 * L),
    ("is saal paune do crore", "turnover_current", 175 * L),
])
def test_indian_numbers(text, slot, value):
    assert hear(text).facts[slot] == pytest.approx(value)


@pytest.mark.parametrize("text,value", [("chautees lakh ke aas paas", 34 * L), ("ab taintaalis lakh ho gaya", 43 * L),
                                        ("tentalis lakh", 43 * L), ("chauntis lakh", 34 * L)])
def test_spelling_variants(text, value):
    assert hear(text, "turnover_current").facts["turnover_current"] == value


def test_unknown_answers():
    assert hear("pata nahi, Meesho bhejta hai", "ecom_intra_only").facts["ecom_intra_only"] == "unknown"
    assert hear("2021 mein liya tha, band ho gaya", "previous_gstin").facts["previous_gstin"] is True


def test_bare_number_for_asked_slot_is_lakh():
    assert hear("pachas", "turnover_current").facts["turnover_current"] == 50 * L


def test_two_years_in_one_sentence():
    f = hear("pichle saal 60 lakh ki bikri thi, is saal 65 lakh hogi").facts
    assert f["turnover_last"] == 60 * L and f["turnover_current"] == 65 * L


@pytest.mark.parametrize("text,state", [("Lucknow mein dukaan", "uttar pradesh"), ("पटना में दुकान", "bihar"),
                                        ("shop in Hyderabad", "telangana"), ("Imphal", "manipur")])
def test_states(text, state):
    assert hear(text).facts["state"] == state


def test_languages():
    assert hear("मेरी दुकान है").lang == "hi"
    assert hear("meri dukaan hai aur bikri 20 lakh").lang == "hi"
    assert hear("I have a shop in Pune").lang == "en"
    assert hear("haan").lang is None


def test_safety_intents():
    h = hear("mera OTP 482913 hai")
    assert h.otp
    assert hear("aap hi register kar do").file_request
    assert hear("pakka milega na approval").approval_request
    assert hear("1234 5678 9012 mera aadhaar hai").aadhaar_number
    assert "notice" in hear("GST notice aaya hai").escalate
    assert "not_proprietor" in hear("we are a partnership firm").escalate


def test_yes_no_fill_asked_boolean():
    assert hear("haan", "inter_state").facts == {"inter_state": True}
    assert hear("nahi", "ecommerce").facts == {"ecommerce": False}
