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
    for u in ["kirana shop in Lucknow, this year 48 lakh, last year 20 lakh", "yes", "no", "no", "no", "0", "yes", "no", "yes",
              "own shop, all documents there"]:
        dialog.turn(s.id, u)
    p = pack.build(s)
    md = pack.to_markdown(p)
    assert "NOT FILED" in md and "approved" not in md.lower()
    assert p["mock_reg01"]["Part A"]["PAN"].startswith("[")
    assert pack.to_pdf(p)[:4] == b"%PDF"
