"""The GST limits in every State and Union Territory. The expected figures are written out here by hand from section 22,
Notification 10/2019 and section 10, not read from the app's own rulebook, so a wrong figure in the rulebook fails."""
import pytest

from app import dialog, replies, webapi
from app.rules import CRORE, LAKH, STATES, Facts, evaluate, requirements

TEN = {"manipur", "mizoram", "nagaland", "tripura"}
TWENTY = {"arunachal pradesh", "meghalaya", "puducherry", "sikkim", "telangana", "uttarakhand"}
FORTY = {"andhra pradesh", "assam", "bihar", "chhattisgarh", "goa", "gujarat", "haryana", "himachal pradesh", "jharkhand", "karnataka",
         "kerala", "madhya pradesh", "maharashtra", "odisha", "punjab", "rajasthan", "tamil nadu", "uttar pradesh", "west bengal",
         "andaman and nicobar islands", "chandigarh", "dadra and nagar haveli and daman and diu", "delhi", "jammu and kashmir",
         "ladakh", "lakshadweep"}
SMALL_COMPOSITION = {"arunachal pradesh", "manipur", "meghalaya", "mizoram", "nagaland", "sikkim", "tripura", "uttarakhand"}
ALL = sorted(TEN | TWENTY | FORTY)


def limit(state, kind):
    if state in TEN:
        return 10 * LAKH
    return 40 * LAKH if state in FORTY and kind == "goods" else 20 * LAKH


def shop(state, kind="goods", sales=5 * LAKH, **kw):
    f = Facts(state=state, supply_kind="goods" if kind == "tobacco" else kind, notified_goods=kind == "tobacco", turnover_current=sales,
              turnover_last=0, inter_state=False, ecommerce=False, previous_gstin=False)
    for k, v in kw.items():
        setattr(f, k, v)
    return f


def test_every_state_and_union_territory_is_here():
    assert len(ALL) == 36 and set(ALL) == set(STATES)


@pytest.mark.parametrize("where", ["below", "exactly", "above"])
@pytest.mark.parametrize("kind", ["goods", "tobacco", "services"])
@pytest.mark.parametrize("state", ALL)
def test_registration_is_needed_only_above_the_limit(state, kind, where):
    top = limit(state, kind)
    d = evaluate(shop(state, kind, {"below": top / 2, "exactly": top, "above": top + 1}[where]))
    assert d.threshold == top
    assert d.status == ("REQUIRED" if where == "above" else "NOT_REQUIRED")
    assert d.sources(), "an answer without a source"


@pytest.mark.parametrize("state", ALL)
def test_sales_to_another_state_need_registration_from_the_first_rupee(state):
    assert evaluate(shop(state, sales=1000, inter_state=True)).status == "REQUIRED"


@pytest.mark.parametrize("state", ALL)
def test_only_tax_free_goods_never_need_registration(state):
    assert evaluate(shop(state, sales=3 * CRORE, sells_exempt=True, exempt_only=True)).status == "NOT_REQUIRED"


@pytest.mark.parametrize("over", [False, True])
@pytest.mark.parametrize("state", ALL)
def test_the_composition_scheme_has_its_own_limit(state, over):
    top = 75 * LAKH if state in SMALL_COMPOSITION else 1.5 * CRORE
    last = top + 1 if over else top
    r7 = next(r for r in requirements(shop(state, sales=45 * LAKH, turnover_last=last)) if r["id"] == "R7")
    assert r7["label"] == ("NOT_APPLICABLE" if over else "CONDITIONAL")


@pytest.mark.parametrize("state", ALL)
def test_a_range_across_the_limit_is_asked_about_not_guessed(state):
    top = limit(state, "goods")
    d = evaluate(shop(state, sales=top, bounds={"turnover_current": [top * 0.8, top * 1.2]}))
    assert d.status == "INCOMPLETE" and d.ambiguity == "range_spans_limit"


def confirm(lang, line):
    sid = webapi.start(lang)["session"]["id"]
    held = webapi.turn(sid, line)["session"]["pending"]
    webapi.turn(sid, "yes" if lang == "en" else "हाँ")
    return held.get("state"), dialog.SESSIONS[sid].facts.state


@pytest.mark.parametrize("state", ALL)
def test_the_state_is_understood_in_english(state):
    assert confirm("en", f"My shop is in {state.title()}") == (state, state)


@pytest.mark.parametrize("state", ALL)
def test_the_state_is_understood_in_hindi(state):
    assert confirm("hi", f"मेरी दुकान {replies.STATE_HI[state]} में है") == (state, state)


@pytest.mark.parametrize("state", ALL)
def test_the_bare_name_of_the_state_is_enough(state):
    assert confirm("hi", replies.STATE_HI[state])[1] == state
