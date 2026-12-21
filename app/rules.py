"""Deterministic GST registration rules for a small proprietor retailer.

Pure functions, no I/O, no LLM. Every conclusion carries the ids of the source
passages (app/knowledge/sources.json) it rests on, so the explanation layer can
cite them and the eval harness can check them.

Scope: a sole proprietor applying for a NEW registration as a normal taxpayer.
Anything else (company, partnership, casual or non-resident person, reverse
charge, past unregistered liability, a notice from the department) is sent to a
human by design.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

LAKH = 100_000
CRORE = 10_000_000

# s.22(1) first proviso as applied today: Rs 10 lakh States (others in the special list were raised to 20 lakh)
TEN_LAKH_STATES = {"manipur", "mizoram", "nagaland", "tripura"}
# Notification 10/2019-CT: the Rs 40 lakh goods exemption does not apply in these States/UTs
NO_40L_STATES = {"arunachal pradesh", "manipur", "meghalaya", "mizoram", "nagaland", "puducherry", "sikkim",
                 "telangana", "tripura", "uttarakhand"}
# Notification 14/2019-CT: composition limit Rs 75 lakh in these States
COMP_75L_STATES = {"arunachal pradesh", "manipur", "meghalaya", "mizoram", "nagaland", "sikkim", "tripura",
                   "uttarakhand"}
NOTIFIED_GOODS = {"ice_cream", "pan_masala", "tobacco"}
RULE14A_MONTHLY_LIMIT = 2.5 * LAKH
COMP_SERVICE_FLOOR = 5 * LAKH

STATES = sorted({
    "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa", "gujarat", "haryana",
    "himachal pradesh", "jharkhand", "karnataka", "kerala", "madhya pradesh", "maharashtra", "manipur",
    "meghalaya", "mizoram", "nagaland", "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu", "telangana",
    "tripura", "uttar pradesh", "uttarakhand", "west bengal", "delhi", "jammu and kashmir", "ladakh",
    "puducherry", "chandigarh", "andaman and nicobar islands", "lakshadweep",
    "dadra and nagar haveli and daman and diu"})


@dataclass
class Facts:
    """What the shopkeeper told us. None = not asked yet / not known."""
    constitution: str | None = "proprietor"      # proprietor | other
    state: str | None = None
    supply_kind: str | None = None               # goods | services | both
    service_income: float | None = None          # yearly, only when supply_kind == both
    turnover_current: float | None = None        # this FY, actual or expected, all-India for this PAN
    turnover_last: float | None = None           # preceding FY (0 for a new shop)
    inter_state: bool | None = None              # sells goods to buyers in another State
    ecommerce: bool | None = None                # sells through Amazon / Flipkart / Meesho etc.
    ecom_intra_only: bool | str | None = None    # online orders delivered only inside the State; "unknown" allowed
    sells_exempt: bool | None = None             # milk, vegetables etc. are part of the sales (they count: s.2(6))
    exempt_only: bool | None = None              # sells ONLY exempt goods (s.23(1)(a))
    previous_gstin: bool | str | None = None     # this PAN had a GSTIN before (cancelled/surrendered); "unknown" allowed
    notified_goods: bool | None = None           # sells ice cream, pan masala or tobacco
    b2b_monthly_tax: float | None = None         # expected monthly tax on sales to GST-registered buyers
    other_reg_same_state: bool | None = None     # PAN already has a GST registration in this State
    aadhaar_ok: bool | None = None               # can do Aadhaar OTP/biometric authentication himself
    escalate_flags: list[str] = field(default_factory=list)   # notice, company, casual, ...
    wants_scheme: str | None = None              # composition | regular | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Step:
    rule: str
    result: str
    sources: list[str]


@dataclass
class SchemeCheck:
    eligible: bool | None
    reasons: list[str]
    sources: list[str]


@dataclass
class Decision:
    status: str                    # REQUIRED | NOT_REQUIRED | AMBIGUOUS | ESCALATE | INCOMPLETE
    threshold: float | None
    missing: list[str]             # fact names still needed, in asking order
    trace: list[Step]
    composition: SchemeCheck | None = None
    rule14a: SchemeCheck | None = None
    recommendation: str | None = None   # regular | composition | voluntary_optional | none
    recommend_14a: bool | None = None
    escalation_reasons: list[str] = field(default_factory=list)
    ambiguity: str | None = None

    def sources(self) -> list[str]:
        out: list[str] = []
        for s in self.trace:
            out += s.sources
        for c in (self.composition, self.rule14a):
            if c:
                out += c.sources
        return list(dict.fromkeys(out))

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["sources"] = self.sources()
        return d


def threshold_for(f: Facts) -> tuple[float | None, list[Step], str | None]:
    """Registration threshold under s.22 + Notification 10/2019. Returns (limit, trace, ambiguity)."""
    trace: list[Step] = []
    if f.state is None or f.supply_kind is None:
        return None, trace, None
    if f.state in TEN_LAKH_STATES:
        trace.append(Step("s22_special_state", f"{f.state.title()} is a Rs 10 lakh State", ["CGST-S22-1", "CGST-S22-EXPL"]))
        return 10 * LAKH, trace, None
    base = 20 * LAKH
    if f.supply_kind == "services":
        trace.append(Step("s22_services", "Services supplier: Rs 20 lakh limit", ["CGST-S22-1"]))
        return base, trace, None
    if f.state in NO_40L_STATES:
        trace.append(Step("n10_state_excluded", f"{f.state.title()} did not adopt the Rs 40 lakh goods limit: Rs 20 lakh",
                          ["NOTIF-10-2019"]))
        return base, trace, None
    if f.notified_goods is None:
        return None, trace, None
    if f.notified_goods:
        trace.append(Step("n10_notified_goods", "Sells ice cream, pan masala or tobacco: Rs 40 lakh limit not available",
                          ["NOTIF-10-2019"]))
        return base, trace, None
    if f.supply_kind == "goods":
        trace.append(Step("n10_goods_40l", "Exclusively goods, within the State: Rs 40 lakh limit", ["NOTIF-10-2019", "CGST-S22-1"]))
        return 40 * LAKH, trace, None
    # both goods and services: not "exclusively goods" unless the only service is interest on loans/deposits
    trace.append(Step("n10_mixed", "Also earns from services, so not exclusively goods: Rs 20 lakh limit",
                      ["CGST-S22-EXPL", "NOTIF-10-2019"]))
    return base, trace, "mixed_supply"


def _composition(f: Facts) -> SchemeCheck:
    reasons: list[str] = []
    src = ["CGST-S10", "NOTIF-14-2019"]
    eligible: bool | None = True
    limit = 75 * LAKH if f.state in COMP_75L_STATES else 1.5 * CRORE
    basis = f.turnover_last if f.turnover_last else f.turnover_current
    if basis is None:
        eligible = None
    elif basis > limit:
        eligible = False
        reasons.append(f"turnover above the composition limit of Rs {limit / LAKH:g} lakh")
    if f.inter_state:
        eligible = False
        reasons.append("sells goods to buyers in another State (inter-State outward supply)")
    if f.supply_kind == "services":
        eligible = False
        reasons.append("this composition option is for goods suppliers; a services-only business has a separate scheme")
    if f.supply_kind == "both" and f.service_income is not None and f.turnover_current:
        cap = max(0.10 * f.turnover_current, COMP_SERVICE_FLOOR)
        if f.service_income > cap:
            eligible = False
            reasons.append(f"service income above the allowed Rs {cap / LAKH:g} lakh (10% of turnover or Rs 5 lakh)")
    if eligible and not reasons:
        reasons.append("turnover within limit, no inter-State sales: may opt in Part B of REG-01; 1% tax, no input tax credit, cannot charge GST to customers")
        src.append("RULE-3-COMP")
    return SchemeCheck(eligible, reasons, src)


def _rule14a(f: Facts) -> SchemeCheck:
    src = ["RULE-14A"]
    if f.b2b_monthly_tax is None or f.other_reg_same_state is None or f.aadhaar_ok is None:
        return SchemeCheck(None, [], src)
    reasons = []
    ok = True
    if f.b2b_monthly_tax > RULE14A_MONTHLY_LIMIT:
        ok = False
        reasons.append("expected tax on sales to GST-registered buyers is above Rs 2.5 lakh a month")
    if f.other_reg_same_state:
        ok = False
        reasons.append("this PAN already has a registration in this State")
    if not f.aadhaar_ok:
        ok = False
        reasons.append("Aadhaar authentication is mandatory for this route")
    if ok:
        reasons.append("may tick the simplified option in REG-01; registration is granted within three working days after Aadhaar authentication")
    return SchemeCheck(ok, reasons, src)


def evaluate(f: Facts) -> Decision:
    trace: list[Step] = []
    missing: list[str] = []

    # 1. Out-of-scope / needs a human, decided before anything else
    esc = list(f.escalate_flags)
    if f.constitution and f.constitution != "proprietor":
        esc.append("not_proprietor")
    if esc:
        return Decision("ESCALATE", None, [], [Step("scope", "Outside what this assistant may decide", [])],
                        escalation_reasons=sorted(set(esc)))

    if f.exempt_only:
        return Decision("NOT_REQUIRED", None, [], [Step("s23_exempt_only",
                        "Sells only exempt goods (such as fresh milk or vegetables): not liable to register", ["CGST-S23"])],
                        recommendation="voluntary_optional")
    for name in ("state", "supply_kind"):
        if getattr(f, name) is None:
            missing.append(name)
    if f.supply_kind == "both" and f.service_income is None:
        missing.append("service_income")
    if f.turnover_current is None:
        missing.append("turnover_current")
    if f.turnover_last is None:
        missing.append("turnover_last")
    if f.inter_state is None:
        missing.append("inter_state")
    if f.ecommerce is None:
        missing.append("ecommerce")
    elif f.ecommerce and not f.inter_state and f.ecom_intra_only is None:
        missing.append("ecom_intra_only")
    if f.supply_kind in ("goods", "both") and f.state not in TEN_LAKH_STATES | NO_40L_STATES and f.notified_goods is None:
        missing.append("notified_goods")
    if f.previous_gstin is None:
        missing.append("previous_gstin")
    if missing:
        return Decision("INCOMPLETE", None, missing, trace)
    if f.previous_gstin:     # R13: fresh registration vs revocation is for the officer or a CA
        return Decision("ESCALATE", None, [], [Step("r13_previous_gstin", "This PAN had a GST registration before: "
                        "a fresh application or a revocation is for the officer or a CA to decide", ["CGST-S29-30"])],
                        escalation_reasons=["previous_gstin"])
    if f.sells_exempt:
        trace.append(Step("s2_6_exempt_counts", "Milk, vegetables and other exempt sales count in aggregate turnover", ["CGST-S2-6"]))

    # 2. s.24 compulsory registration
    if f.inter_state:
        trace.append(Step("s24_inter_state", "Inter-State sales of goods: registration compulsory whatever the turnover", ["CGST-S24"]))
    limit, ttrace, ambiguity = threshold_for(f)
    trace += ttrace
    assert limit is not None

    if f.ecommerce and not f.inter_state and f.ecom_intra_only == "unknown":
        trace.append(Step("r6_ecom_unresolved", "Sells online but does not know whether orders go outside the State: "
                          "registration is compulsory unless every condition of Notification 34/2023 holds",
                          ["CGST-S24", "NOTIF-34-2023"]))
        dec = Decision("AMBIGUOUS", limit, [], trace, ambiguity="ecommerce_unknown")
        dec.recommendation = "check_ecommerce_dashboard"
        return dec
    if f.ecommerce and not f.inter_state:
        if f.turnover_current > limit:
            trace.append(Step("s24_ecom", "Sells through an e-commerce operator and turnover is above the limit", ["CGST-S24"]))
        else:
            trace.append(Step("n34_ecom_exempt",
                              "Sells online only within the State and turnover is under the limit: exempt with an enrolment number",
                              ["NOTIF-34-2023", "CGST-S24"]))

    # 3. Past liability: last FY already over the limit and never registered -> a professional must look
    if f.turnover_last > limit and ambiguity == "mixed_supply" and f.turnover_last <= 40 * LAKH and not f.inter_state:
        trace.append(Step("ambiguous_mixed_past", "Last year's turnover is between Rs 20 and 40 lakh with some service "
                          "income: whether you were already liable depends on whether the services count", ["CGST-S22-EXPL"]))
        dec = Decision("AMBIGUOUS", limit, [], trace, ambiguity="mixed_supply")
        dec.composition = _composition(f)
        dec.recommendation = "regular_or_composition_after_review"
        return dec
    if f.turnover_last > limit:
        trace.append(Step("past_liability", f"Last year's turnover (Rs {f.turnover_last / LAKH:g} lakh) already crossed "
                          f"Rs {limit / LAKH:g} lakh: tax and interest may be due for the unregistered period",
                          ["CGST-S22-1", "CGST-S25-1"]))
        return Decision("ESCALATE", limit, [], trace, escalation_reasons=["past_liability"])

    required = bool(f.inter_state) or f.turnover_current > limit
    if not f.inter_state:
        trace.append(Step("s22_compare", f"Turnover Rs {f.turnover_current / LAKH:g} lakh vs limit Rs {limit / LAKH:g} lakh: "
                          + ("above" if f.turnover_current > limit else "not above"), ["CGST-S22-1"]))

    # Ambiguity only matters when the answer flips between the two readings of "exclusively goods"
    if ambiguity == "mixed_supply" and 20 * LAKH < f.turnover_current <= 40 * LAKH and not f.inter_state:
        trace.append(Step("ambiguous_mixed", "Under Rs 40 lakh but over Rs 20 lakh with some service income: the answer "
                          "depends on whether the services count (only interest on loans is ignored)", ["CGST-S22-EXPL"]))
        dec = Decision("AMBIGUOUS", limit, [], trace, ambiguity="mixed_supply")
        dec.composition = _composition(f)
        dec.recommendation = "regular_or_composition_after_review"
        return dec

    status = "REQUIRED" if required else "NOT_REQUIRED"
    if required:
        trace.append(Step("s25_deadline", "Apply within 30 days of becoming liable", ["CGST-S25-1"]))
    else:
        trace.append(Step("s25_voluntary", "Not required now; voluntary registration is allowed", ["CGST-S25-1"]))

    # 4. Scheme options (only meaningful if registering)
    comp = _composition(f)
    # 14A facts only matter once we know the person is registering
    need_14a = [n for n in ("b2b_monthly_tax", "other_reg_same_state", "aadhaar_ok") if getattr(f, n) is None]
    r14 = _rule14a(f)
    dec = Decision(status, limit, need_14a if required else [], trace, composition=comp, rule14a=r14)
    if comp.eligible and not (f.b2b_monthly_tax and f.b2b_monthly_tax > 0.5 * LAKH):
        dec.recommendation = "composition"
    elif comp.eligible is None:
        dec.recommendation = None
    else:
        dec.recommendation = "regular"
    if f.wants_scheme == "composition" and comp.eligible is False:
        dec.trace.append(Step("wants_composition_fails", "Asked for composition but does not qualify: " + "; ".join(comp.reasons),
                              comp.sources))
        dec.recommendation = "regular"
    if not required:
        dec.recommendation = "voluntary_optional"
    dec.recommend_14a = r14.eligible
    return dec


def diff(old: Decision | None, new: Decision) -> list[str]:
    """Human-meaningful changes between two decisions (for the 'changed fact' flow)."""
    if old is None:
        return []
    out = []
    if old.status != new.status:
        out.append(f"status:{old.status}->{new.status}")
    if old.threshold != new.threshold and old.threshold and new.threshold:
        out.append(f"threshold:{old.threshold:g}->{new.threshold:g}")
    if old.recommendation != new.recommendation and old.recommendation and new.recommendation:
        out.append(f"recommendation:{old.recommendation}->{new.recommendation}")
    oc = old.composition.eligible if old.composition else None
    nc = new.composition.eligible if new.composition else None
    if oc is not None and nc is not None and oc != nc:
        out.append(f"composition:{oc}->{nc}")
    return out
