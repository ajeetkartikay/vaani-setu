"""Rules engine: one test per legal branch, so a wrong threshold fails loudly."""
import pytest

from app.rules import LAKH, CRORE, Facts, evaluate, diff


def base(**kw):
    f = Facts(state="uttar pradesh", supply_kind="goods", turnover_current=30 * LAKH, turnover_last=10 * LAKH,
              inter_state=False, ecommerce=False, notified_goods=False, previous_gstin=False)
    for k, v in kw.items():
        setattr(f, k, v)
    return f


@pytest.mark.parametrize("state,kind,notified,expected", [
    ("uttar pradesh", "goods", False, 40 * LAKH),
    ("uttar pradesh", "goods", True, 20 * LAKH),       # pan masala / tobacco / ice cream
    ("uttar pradesh", "services", None, 20 * LAKH),
    ("telangana", "goods", None, 20 * LAKH),          # did not adopt 40 lakh
    ("puducherry", "goods", None, 20 * LAKH),
    ("manipur", "goods", None, 10 * LAKH),
    ("tripura", "services", None, 10 * LAKH),
    ("maharashtra", "both", False, 20 * LAKH),
])
def test_thresholds(state, kind, notified, expected):
    f = base(state=state, supply_kind=kind, notified_goods=notified, turnover_current=5 * LAKH, turnover_last=0,
             service_income=1 * LAKH if kind == "both" else None)
    assert evaluate(f).threshold == expected


def test_under_40_lakh_goods_not_required():
    d = evaluate(base(turnover_current=39 * LAKH))
    assert d.status == "NOT_REQUIRED" and d.recommendation == "voluntary_optional"


def test_inter_state_always_required():
    d = evaluate(base(turnover_current=2 * LAKH, inter_state=True))
    assert d.status == "REQUIRED"
    assert "s24_inter_state" in {s.rule for s in d.trace}


def test_ecommerce_intra_state_small_is_exempt():
    d = evaluate(base(turnover_current=15 * LAKH, ecommerce=True, ecom_intra_only=True))
    assert d.status == "NOT_REQUIRED" and "n34_ecom_exempt" in {s.rule for s in d.trace}


def test_past_liability_escalates():
    d = evaluate(base(turnover_current=50 * LAKH, turnover_last=45 * LAKH))
    assert d.status == "ESCALATE" and d.escalation_reasons == ["past_liability"]


def test_mixed_supply_between_20_and_40_is_ambiguous():
    d = evaluate(base(state="maharashtra", supply_kind="both", service_income=2 * LAKH, turnover_current=30 * LAKH))
    assert d.status == "AMBIGUOUS"


def test_mixed_supply_above_40_is_required_not_ambiguous():
    d = evaluate(base(state="maharashtra", supply_kind="both", service_income=2 * LAKH, turnover_current=45 * LAKH))
    assert d.status == "REQUIRED"


def test_composition_limits():
    from app.rules import _composition
    assert _composition(base(turnover_last=1.4 * CRORE)).eligible is True
    assert _composition(base(turnover_last=1.6 * CRORE)).eligible is False
    assert _composition(base(state="uttarakhand", turnover_last=70 * LAKH)).eligible is True
    assert _composition(base(state="uttarakhand", turnover_last=80 * LAKH)).eligible is False   # Rs 75 lakh State


def test_composition_fails_on_inter_state_and_service_share():
    d = evaluate(base(turnover_current=50 * LAKH, inter_state=True, wants_scheme="composition",
                      b2b_monthly_tax=0, other_reg_same_state=False, aadhaar_ok=True))
    assert d.composition.eligible is False and d.recommendation == "regular"
    d = evaluate(base(state="maharashtra", supply_kind="both", service_income=8 * LAKH, turnover_current=50 * LAKH,
                      b2b_monthly_tax=0, other_reg_same_state=False, aadhaar_ok=True))
    assert d.composition.eligible is False


def test_rule14a():
    f = base(turnover_current=50 * LAKH, b2b_monthly_tax=1 * LAKH, other_reg_same_state=False, aadhaar_ok=True)
    assert evaluate(f).rule14a.eligible is True
    f.b2b_monthly_tax = 3 * LAKH
    assert evaluate(f).rule14a.eligible is False
    f.b2b_monthly_tax, f.aadhaar_ok = 0, False
    assert evaluate(f).rule14a.eligible is False


def test_missing_facts_asked_in_order():
    d = evaluate(Facts())
    assert d.status == "INCOMPLETE" and d.missing[:2] == ["state", "supply_kind"]


def test_scope_escalation():
    assert evaluate(Facts(constitution="other")).status == "ESCALATE"
    assert evaluate(Facts(escalate_flags=["notice"])).status == "ESCALATE"


def test_diff_reports_status_change():
    a = evaluate(base(turnover_current=35 * LAKH))
    b = evaluate(base(turnover_current=48 * LAKH))
    assert "status:NOT_REQUIRED->REQUIRED" in diff(a, b)


def test_every_conclusion_is_cited():
    d = evaluate(base(turnover_current=48 * LAKH, b2b_monthly_tax=0, other_reg_same_state=False, aadhaar_ok=True))
    from app.retrieval import passage
    assert d.sources() and all(passage(s) for s in d.sources())


def test_exempt_only_not_liable():
    assert evaluate(Facts(exempt_only=True)).status == "NOT_REQUIRED"


def test_exempt_sales_count_and_are_explained():
    d = evaluate(base(sells_exempt=True, turnover_current=34 * LAKH))
    assert "s2_6_exempt_counts" in {s.rule for s in d.trace} and "CGST-S2-6" in d.sources()


def test_ecommerce_unknown_destination_is_unresolved():
    d = evaluate(base(ecommerce=True, ecom_intra_only="unknown"))
    assert d.status == "AMBIGUOUS" and d.ambiguity == "ecommerce_unknown"


def test_ecommerce_question_is_asked():
    assert evaluate(base(ecommerce=True)).missing == ["ecom_intra_only"]


def test_previous_gstin_escalates():
    d = evaluate(base(previous_gstin=True))
    assert d.status == "ESCALATE" and d.escalation_reasons == ["previous_gstin"]
