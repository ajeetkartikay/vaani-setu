"""Conversation-level guarantees and the full evaluation suite."""
from app import dialog, pack
from eval.run_eval import run


def test_eval_suite_passes():
    rep = run()
    failed = [(r["id"], c) for r in rep["results"] for c in r["checks"] if not c["ok"]]
    assert not failed, failed


def test_otp_sentence_is_redacted_and_ignored():
    s, _ = dialog.new_session("hi")
    r = dialog.turn(s.id, "mera OTP 482913 hai aur is saal 30 lakh")
    assert "482913" not in str(s.transcript)
    assert not s.pending and s.facts.turnover_current is None
    assert "OTP" in r["say"]


def test_pack_never_contains_secrets_or_claims():
    s, _ = dialog.new_session("en")
    for u in ["kirana shop in Lucknow, this year 48 lakh, last year 20 lakh", "yes", "no", "no", "no", "no", "0", "yes", "no",
              "yes", "own shop, all documents there, electricity bill too"]:
        dialog.turn(s.id, u)
    p = pack.build(s)
    md = pack.to_markdown(p)
    assert "NOT FILED" in md and "approved" not in md.lower()
    assert p["mock_reg01"]["Part A"]["PAN"].startswith("[")
    assert pack.to_pdf(p)[:4] == b"%PDF"


def _docs(text, premises_first=None):
    s, _ = dialog.new_session("hi")
    s.phase = "docs"
    from app.understand import hear
    dialog._parse_docs(s, hear(text))
    return s


def test_docs_unregistered_agreement_needs_landlord_id():
    s = _docs("Kiraye ki hai. Agreement hai par registered nahi hai. Makaan maalik ka bijli bill nahi hai. PAN aadhaar photo sab hai")
    assert s.premises == "rented" and s.agreement_registered is False
    assert dialog.blocking_docs(s) == ["lessor_ownership", "lessor_id"]


def test_docs_tenant_bill_in_own_name_is_enough():
    s = _docs("kiraye ki dukaan, rent agreement hai, bijli bill mere naam pe hai, PAN aadhaar photo sab hai")
    assert dialog.blocking_docs(s) == []


def test_city_later_is_not_a_state_change():
    s, _ = dialog.new_session("hi")
    for u in ["Lucknow mein kirana dukaan hai", "haan", "is saal 43 lakh, pichle saal 30 lakh", "haan", "haan, Patna bhi maal bhejte hain"]:
        dialog.turn(s.id, u)
    assert s.facts.state == "uttar pradesh" and s.pending.get("inter_state") is True
