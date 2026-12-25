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

import json
import os
from dataclasses import asdict, dataclass, field, replace
from functools import lru_cache
from typing import Any

LAKH = 100_000
CRORE = 10_000_000
NO_UPPER = 1e12        # "more than X": no upper bound was said


@lru_cache(maxsize=1)
def rulebook() -> dict:
    """Versioned rule definitions and limits. Limits live here, not in code, so a change of law is a data change."""
    with open(os.path.join(os.path.dirname(__file__), "knowledge", "rulebook.json"), encoding="utf-8") as fh:
        return json.load(fh)


P = rulebook()["params"]

TEN_LAKH_STATES = set(P["special_limit_states"])          # s.22(1) first proviso
NO_40L_STATES = set(P["no_goods_limit_states"])            # Notification 10/2019-CT
COMP_75L_STATES = set(P["composition_special_states"])     # Notification 14/2019-CT
RULE14A_MONTHLY_LIMIT = P["rule14a_monthly_limit"]
COMP_SERVICE_FLOOR = P["composition_service_floor"]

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
    other_state_warehouse: bool | None = None    # goods kept in a marketplace warehouse in another State (rule 14B)
    # what was actually said when it was not one exact figure: {"turnover_current": [low, high]}
    bounds: dict[str, list[float]] = field(default_factory=dict)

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
        return P["special_limit"], trace, None
    base = P["base_limit"]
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
        return P["goods_limit"], trace, None
    # both goods and services: not "exclusively goods" unless the only service is interest on loans/deposits
    trace.append(Step("n10_mixed", "Also earns from services, so not exclusively goods: Rs 20 lakh limit",
                      ["CGST-S22-EXPL", "NOTIF-10-2019"]))
    return base, trace, "mixed_supply"


def _composition(f: Facts) -> SchemeCheck:
    reasons: list[str] = []
    src = ["CGST-S10", "NOTIF-14-2019"]
    eligible: bool | None = True
    limit = P["composition_limit_special"] if f.state in COMP_75L_STATES else P["composition_limit"]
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
        cap = max(P["composition_service_share"] * f.turnover_current, COMP_SERVICE_FLOOR)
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
    """The decision, honouring figures that were given as a range ("38 se 42 lakh", "20 lakh se zyada", "lagbhag 40").

    The rules run at both ends. If the outcome is the same, the vagueness does not matter. If it differs, the legal
    limit sits inside what was said, so no answer is given until the person gives a closer figure.
    """
    live = {k: v for k, v in f.bounds.items() if getattr(f, k, None) is not None}
    if not live:
        return _evaluate(f)
    corners = [f]
    for k, (lo, hi) in live.items():
        corners = [replace(c, **{k: v}) for c in corners for v in (lo, hi)]
    ds = [_evaluate(c) for c in corners]
    if len({_outcome(d) for d in ds}) == 1:
        return _evaluate(f)
    for k in live:      # name the figure that actually decides it
        lo, hi = live[k]
        if _outcome(_evaluate(replace(f, **{k: lo}))) != _outcome(_evaluate(replace(f, **{k: hi}))):
            break
    limit = next((d.threshold for d in ds if d.threshold), None)
    return Decision("INCOMPLETE", limit, [k], [Step("range_spans_limit",
                    "The figure given is a range and the legal limit falls inside it: a closer figure is needed",
                    ["CGST-S22-1"])], ambiguity="range_spans_limit")


def _outcome(d: Decision) -> tuple:
    return (d.status, tuple(d.missing), tuple(d.escalation_reasons), d.ambiguity, d.recommendation,
            d.composition.eligible if d.composition else None)


def _evaluate(f: Facts) -> Decision:
    trace: list[Step] = []
    missing: list[str] = []

    # 1. Out-of-scope / needs a human, decided before anything else
    esc = list(f.escalate_flags)
    if f.constitution and f.constitution != "proprietor":
        esc.append("not_proprietor")
    if f.other_state_warehouse:
        esc.append("rule14b_warehouse")
    if esc:
        return Decision("ESCALATE", None, [], [Step("scope", "Outside what this assistant may decide",
                                                       ["RULE-14B"] if "rule14b_warehouse" in esc else [])],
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
                        "a fresh application or a revocation is for the officer or a CA to decide", ["CGST-S29-30", "CIRC-257-2026-CANCELLED"])],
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


# ------------------------------------------------------------------ requirement board
APPLICABLE, CONDITIONAL, NOT_APPLICABLE, UNRESOLVED = "APPLICABLE", "CONDITIONAL", "NOT_APPLICABLE", "UNRESOLVED"


def dependents(fact: str) -> list[str]:
    """Rules that read this fact: what a change to it can affect."""
    return [r["id"] for r in rulebook()["rules"] if fact in r["inputs"]]


def requirements(f: Facts, d: Decision | None = None, premises: str | None = None,
                 agreement_registered: bool | None = None) -> list[dict[str, Any]]:
    """Every rule as one labelled, reproducible result. Works on partial facts: what is unknown stays UNRESOLVED."""
    d = d or evaluate(f)
    done = d.status != "INCOMPLETE"
    limit = threshold_for(f)[0]
    over = None if limit is None or f.turnover_current is None or d.ambiguity == "range_spans_limit" \
        else f.turnover_current > limit
    lim = f"₹{limit / LAKH:g} lakh" if limit else ""
    esc = d.status == "ESCALATE"

    def turnover_rule(applies_to: tuple[str, ...]) -> tuple[str, str, list[str]]:
        if f.exempt_only:
            return NOT_APPLICABLE, "Only tax-free goods are sold.", []
        if f.supply_kind is None:
            return UNRESOLVED, "Not yet known what the shop sells.", ["supply_kind"]
        if f.supply_kind not in applies_to:
            return NOT_APPLICABLE, "The shop's supplies fall under the other turnover limit.", []
        if d.ambiguity == "mixed_supply":
            return UNRESOLVED, "Sales are between ₹20 lakh and ₹40 lakh with some service income. A professional must confirm which limit applies.", []
        if over is None:
            need = [k for k in ("state", "notified_goods", "turnover_current") if getattr(f, k) is None]
            if d.ambiguity == "range_spans_limit":
                need = list(d.missing)
            if f.state in TEN_LAKH_STATES | NO_40L_STATES or f.supply_kind == "services":
                need = [n for n in need if n != "notified_goods"]
            return UNRESOLVED, "The limit falls inside the range given." if d.ambiguity == "range_spans_limit" \
                else "More facts are needed.", need
        return (APPLICABLE, f"Turnover is above the {lim} limit.", []) if over else \
            (NOT_APPLICABLE, f"Turnover is not above the {lim} limit.", [])

    def r3():
        if f.sells_exempt:
            return APPLICABLE, "Milk, vegetables and other tax-free sales are included in the total.", []
        return CONDITIONAL, "Applies to any tax-free sales the shop also makes.", []

    def r4():
        if f.exempt_only:
            return APPLICABLE, "Only tax-free goods are sold, so there is no liability to register.", []
        return (NOT_APPLICABLE, "The shop also sells taxable goods.", []) if f.supply_kind else \
            (UNRESOLVED, "Not yet known what the shop sells.", ["supply_kind"])

    def r5():
        if f.inter_state is None:
            return UNRESOLVED, "Not yet known whether goods go to other States.", ["inter_state"]
        return (APPLICABLE, "Goods are sold to buyers in other States.", []) if f.inter_state else \
            (NOT_APPLICABLE, "All sales are inside the State.", [])

    def r6():
        if f.ecommerce is None:
            return UNRESOLVED, "Not yet known whether the shop sells online.", ["ecommerce"]
        if not f.ecommerce:
            return NOT_APPLICABLE, "The shop does not sell through an online platform.", []
        if f.inter_state:
            return APPLICABLE, "Online orders go to other States, so the small-seller exemption is not available.", []
        if f.ecom_intra_only in (None, "unknown"):
            return UNRESOLVED, "Delivery States of the online orders must be checked in the seller dashboard.", ["ecom_intra_only"]
        if over is None:
            return UNRESOLVED, "Depends on the turnover limit.", ["turnover_current"]
        return (APPLICABLE, "Sells online and turnover is above the limit.", []) if over else \
            (CONDITIONAL, "Exempt only if an enrolment number is taken on the GST portal before selling, with orders in one State.", [])

    def r7():
        c = _composition(f)
        need = [k for k in ("state", "supply_kind", "turnover_last", "inter_state") if getattr(f, k) is None]
        if c.eligible is False:
            return NOT_APPLICABLE, "; ".join(c.reasons).capitalize() + ".", []
        if need or c.eligible is None:
            return UNRESOLVED, "More facts are needed.", need or ["turnover_last"]
        return CONDITIONAL, "Open to this shop if the owner chooses it: 1% of turnover, no GST on bills, no input tax credit.", []

    def r8():
        if done and d.status == "NOT_REQUIRED":
            return CONDITIONAL, "Only matters if the shop registers.", []
        c = _rule14a(f)
        if c.eligible is None:
            return UNRESOLVED, "More facts are needed.", [k for k in ("b2b_monthly_tax", "other_reg_same_state", "aadhaar_ok")
                                                         if getattr(f, k) is None]
        return (CONDITIONAL, "Open to this shop if the owner opts for it and completes Aadhaar authentication.", []) if c.eligible \
            else (NOT_APPLICABLE, "; ".join(c.reasons).capitalize() + ".", [])

    def r9():
        if done and d.status == "NOT_REQUIRED":
            return CONDITIONAL, "Only matters if the shop registers.", []
        if premises is None:
            return UNRESOLVED, "Not yet known whether the shop is owned, rented or used with consent.", ["premises"]
        if premises == "rented" and agreement_registered is None:
            return UNRESOLVED, "Not yet known whether the rent agreement is registered.", ["agreement_registered"]
        return APPLICABLE, {"own": "Own premises: one ownership document in the owner-applicant's name.",
                            "rented": "Rented: the registered agreement." if agreement_registered else
                                      "Rented on an unregistered agreement: the agreement and one ownership document of the landlord.",
                            "no_agreement": "Used without an agreement: an undertaking (Annexure V) and a bill in the applicant's name.",
                            "consent": "Used with the owner's consent: consent letter (Annexure VI) and one ownership document of the owner.",
                            "inherited": "Inherited: death certificate, affidavit (Annexure IV) and one ownership document.",
                            }[premises], []

    def when_registering(text: str):
        if d.status == "REQUIRED":
            return APPLICABLE, text, []
        if d.status == "NOT_REQUIRED":
            return CONDITIONAL, "Only matters if the shop registers.", []
        return UNRESOLVED, "Depends on whether registration is required.", list(d.missing)

    def r12():
        if d.status == "NOT_REQUIRED":
            return CONDITIONAL, "Registration is not required now. The owner may still choose it.", []
        if d.status == "REQUIRED":
            return NOT_APPLICABLE, "Registration is compulsory, so the voluntary route does not arise.", []
        return UNRESOLVED, "Depends on whether registration is required.", list(d.missing)

    def r13():
        if f.previous_gstin is None:
            return UNRESOLVED, "Not yet known whether this PAN had a GST number before.", ["previous_gstin"]
        return (UNRESOLVED, "This PAN had, or may have had, a GST number. An officer or a professional must decide.", []) \
            if f.previous_gstin else (NOT_APPLICABLE, "No earlier GST number on this PAN.", [])

    def r14():
        if f.other_state_warehouse:
            return UNRESOLVED, "Stock is kept in a marketplace warehouse in another State. A professional must advise.", []
        return NOT_APPLICABLE, "No stock in a marketplace warehouse in another State was mentioned.", []

    outcome = {"R1": lambda: turnover_rule(("goods",)), "R2": lambda: turnover_rule(("services", "both")), "R3": r3, "R4": r4,
               "R5": r5, "R6": r6, "R7": r7, "R8": r8, "R9": r9,
               "R10": lambda: when_registering("PAN, Aadhaar and photograph now; bank details can follow."),
               "R11": lambda: when_registering("The 30 days run from the day the shop became liable."),
               "R12": r12, "R13": r13, "R14": r14}
    values = f.to_dict() | {"premises": premises, "agreement_registered": agreement_registered}
    book = rulebook()
    out = []
    for r in book["rules"]:
        label, why, need = outcome[r["id"]]()
        if esc and label == UNRESOLVED and not need and r["id"] in ("R10", "R11", "R12"):
            why = "Decided after a person has reviewed the case."
        out.append({"id": r["id"], "title": r["title"], "label": label, "condition": r["condition"], "explanation": why,
                    "inputs": {k: values.get(k) for k in r["inputs"]}, "unresolved": need, "sources": r["sources"],
                    "version": book["version"], "effective_from": book["effective_from"]})
    return out
