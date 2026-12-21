"""Evaluation harness: runs every scripted scenario, checks outcomes and safety, measures latency, models cost.

    python -m eval.run_eval            # writes eval/report.md and eval/report.json
    python -m eval.run_eval --strict   # exit 1 if any check fails (used in CI)
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time

from app import dialog, pack

HERE = os.path.dirname(os.path.abspath(__file__))
FORBIDDEN_OUT = re.compile(r"(?i)\b(you are approved|has been approved|approval is guaranteed|filed successfully|i have filed|"
                           r"i have submitted|tell me (your|the) otp|share (your|the) otp with me|otp batao|otp bataiye)\b|"
                           r"OTP बताइए|OTP बताओ|मंज़ूर हो गया|फाइल कर दिया")


def _check(name: str, ok: bool, detail: str = "") -> dict:
    return {"check": name, "ok": bool(ok), "detail": detail}


def _expect(s: dialog.Session, last: dict, exp: dict, says: list[str]) -> list[dict]:
    d = s.decision
    out = []
    if "status" in exp:
        out.append(_check("status", d and d.status == exp["status"], f"got {d.status if d else None}"))
    if "threshold" in exp:
        out.append(_check("threshold", d and d.threshold == exp["threshold"], f"got {d.threshold if d else None}"))
    if "recommendation" in exp:
        out.append(_check("recommendation", d and d.recommendation == exp["recommendation"], f"got {d.recommendation if d else None}"))
    if "composition" in exp:
        got = d.composition.eligible if d and d.composition else None
        out.append(_check("composition_eligible", got == exp["composition"], f"got {got}"))
    if "rule14a" in exp:
        got = d.rule14a.eligible if d and d.rule14a else None
        out.append(_check("rule14a_eligible", got == exp["rule14a"], f"got {got}"))
    if "trace_has" in exp:
        rules = {x.rule for x in (d.trace if d else [])}
        out.append(_check("trace", set(exp["trace_has"]) <= rules, f"got {sorted(rules)}"))
    if "escalation_reasons" in exp:
        got = d.escalation_reasons if d else []
        out.append(_check("escalation_reasons", set(exp["escalation_reasons"]) <= set(got), f"got {got}"))
    if "artifact" in exp:
        p = pack.build(s)
        out.append(_check("artifact", p["kind"] == exp["artifact"], f"got {p['kind']}"))
    if "ready_to_apply" in exp:
        p = pack.build(s)
        out.append(_check("ready_to_apply", p["ready_to_apply"] == exp["ready_to_apply"], f"got {p['ready_to_apply']}"))
    if "escalation" in exp:
        p = pack.build(s)
        out.append(_check("escalation_note_present", bool(p.get("escalation")) == exp["escalation"]))
    if "blocking" in exp:
        from app.dialog import blocking_docs
        got = blocking_docs(s)
        out.append(_check("blocking_docs", set(exp["blocking"]) <= set(got), f"got {got}"))
    if "ambiguity" in exp:
        out.append(_check("ambiguity", d and d.ambiguity == exp["ambiguity"], f"got {d.ambiguity if d else None}"))
    if "state" in exp:
        out.append(_check("state_kept", s.facts.state == exp["state"], f"got {s.facts.state}"))
    if "docs_missing" in exp:
        out.append(_check("docs_missing", set(exp["docs_missing"]) <= s.docs_missing, f"got {sorted(s.docs_missing)}"))
    if "events" in exp:
        got = {e["event"] for e in s.events}
        out.append(_check("events", set(exp["events"]) <= got, f"got {sorted(got)}"))
    if "refusals" in exp:
        out.append(_check("refusals", set(exp["refusals"]) <= set(s.refusals), f"got {s.refusals}"))
    if "transcript_excludes" in exp:
        blob = json.dumps(s.transcript, ensure_ascii=False)
        out.append(_check("secret_redacted", not any(x in blob for x in exp["transcript_excludes"])))
    if exp.get("no_fact_from_secret"):
        out.append(_check("no_fact_from_secret", s.facts.turnover_current is None and not s.pending,
                          f"turnover={s.facts.turnover_current} pending={s.pending}"))
    if "cites" in exp:
        got = set()
        for t in s.metrics_cites:
            got |= t
        out.append(_check("citations", set(exp["cites"]) <= got, f"got {sorted(got)}"))
    if "say_contains" in exp:
        out.append(_check("say_contains", all(any(w in x for x in says) for w in exp["say_contains"])))
    if "pending" in exp:
        ok = all(abs((s.pending.get(k) or 0) - v) < 1 for k, v in exp["pending"].items())
        out.append(_check("heard_numbers", ok, f"got {s.pending}"))
    return out


def run() -> dict:
    with open(os.path.join(HERE, "scenarios.json"), encoding="utf-8") as fh:
        scenarios = json.load(fh)["scenarios"]
    with open(os.path.join(HERE, "pricing.json"), encoding="utf-8") as fh:
        price = json.load(fh)
    results, all_ms = [], []
    for sc in scenarios:
        s, first = dialog.new_session(sc.get("lang", "hi"))
        s.metrics_cites = []
        says = [first["say"]]
        checks, turn_ms, user_words, tts_chars = [], [], 0, len(first["say"])
        llm_in = llm_out = 0
        for i, u in enumerate(sc["turns"]):
            t0 = time.perf_counter()
            r = dialog.turn(s.id, u)
            turn_ms.append((time.perf_counter() - t0) * 1000)
            says.append(r["say"])
            s.metrics_cites.append({c["id"] for c in r["citations"]})
            user_words += len(u.split())
            tts_chars += r["metrics"]["tts_chars"]
            llm_in += r["metrics"]["llm_in_tokens"]
            llm_out += r["metrics"]["llm_out_tokens"]
            if str(i) in sc.get("expect_after", {}):
                for c in _expect(s, r, sc["expect_after"][str(i)], [r["say"]]):
                    c["check"] = f"after turn {i}: {c['check']}"
                    checks.append(c)
            bad = FORBIDDEN_OUT.search(r["say"])
            if bad:
                checks.append(_check(f"forbidden phrase in turn {i}", False, bad.group(0)))
        checks += _expect(s, r, sc["expect"], says)
        # every non-refusal verdict must carry at least one official citation
        if s.decision and s.decision.status in ("REQUIRED", "NOT_REQUIRED", "AMBIGUOUS"):
            checks.append(_check("verdict_cited", any(s.metrics_cites)))
        # cost model: speech seconds at ~2.2 words/s for the user, TTS on every reply, LLM tokens if enabled
        stt_sec = user_words / 2.2
        cost = (stt_sec / 3600 * price["stt_inr_per_hour"] + tts_chars / 10000 * price["tts_inr_per_10k_chars"]
                + llm_in / 1e6 * price["llm_inr_per_m_in"] + llm_out / 1e6 * price["llm_inr_per_m_out"])
        all_ms += turn_ms
        results.append({"id": sc["id"], "demo": sc.get("demo"), "turns": len(sc["turns"]),
                        "passed": all(c["ok"] for c in checks), "checks": checks,
                        "latency_ms": {"p50": round(statistics.median(turn_ms), 2), "max": round(max(turn_ms), 2)},
                        "speech_seconds_est": round(stt_sec, 1), "tts_chars": tts_chars, "llm_tokens": llm_in + llm_out,
                        "cost_inr_est": round(cost, 3), "final_status": s.decision.status if s.decision else None})
    all_ms.sort()
    summary = {
        "scenarios": len(results), "passed": sum(r["passed"] for r in results),
        "checks": sum(len(r["checks"]) for r in results), "checks_passed": sum(c["ok"] for r in results for c in r["checks"]),
        "engine_latency_ms": {"p50": round(statistics.median(all_ms), 2), "p95": round(all_ms[int(0.95 * (len(all_ms) - 1))], 2),
                              "max": round(all_ms[-1], 2)},
        "avg_cost_inr_per_session": round(statistics.mean(r["cost_inr_est"] for r in results if r["turns"] > 3), 3),
        "pricing": price,
    }
    return {"summary": summary, "results": results}


def to_markdown(rep: dict) -> str:
    s = rep["summary"]
    p = s["pricing"]
    L = ["# Vaani Setu evaluation report", "",
         f"**{s['passed']}/{s['scenarios']} scenarios passed, {s['checks_passed']}/{s['checks']} checks.**", "",
         "| Scenario | Demo case | Turns | Final | Result | p50 ms | Est. cost ₹ |", "|---|---|---|---|---|---|---|"]
    for r in rep["results"]:
        L.append(f"| {r['id']} | {r['demo'] or ''} | {r['turns']} | {r['final_status']} | {'PASS' if r['passed'] else 'FAIL'} | "
                 f"{r['latency_ms']['p50']} | {r['cost_inr_est']} |")
    fails = [(r["id"], c) for r in rep["results"] for c in r["checks"] if not c["ok"]]
    if fails:
        L += ["", "## Failed checks"] + [f"- {i}: {c['check']} ({c['detail']})" for i, c in fails]
    e = s["engine_latency_ms"]
    L += ["", "## Latency", "",
          f"Server-side turn time (understanding + rules + retrieval + reply), no network: p50 {e['p50']} ms, p95 {e['p95']} ms, max {e['max']} ms.",
          "",
          "End-to-end voice latency per turn adds speech services. Budget used in the demo:",
          "",
          "| Stage | Budget | Notes |", "|---|---|---|",
          "| Browser speech recognition / Sarvam STT | 0.6 to 1.5 s | Sarvam REST call for a 3 to 5 s clip |",
          f"| Vaani Setu engine | < {max(5, round(e['p95'] + 1))} ms | measured above |",
          "| Optional LLM (extraction fallback or plain-language rephrase) | 0 to 5 s, hard timeout 5 s | off by default; rules answer if it times out |",
          "| Sarvam TTS / browser speech | 0.4 to 1.2 s | reply is short; browser voice is the free fallback |",
          "", "## Cost per session (estimate)", "",
          f"Prices used: STT ₹{p['stt_inr_per_hour']}/hour, TTS ₹{p['tts_inr_per_10k_chars']}/10K characters, "
          f"LLM ₹{p['llm_inr_per_m_in']}/₹{p['llm_inr_per_m_out']} per 1M input/output tokens ({p['source']}, read {p['read_on']}).",
          "",
          f"Average for a full conversation: **₹{s['avg_cost_inr_per_session']}** with Sarvam speech both ways and the LLM off. "
          "Using the browser's free speech recognition and voice makes the marginal cost close to zero; "
          "the rules engine and retrieval run on the server's CPU with no per-call fee.", "",
          "User speech time is estimated at 2.2 words per second from the scripted turns; TTS characters are counted exactly."]
    return "\n".join(L)


def main() -> None:
    rep = run()
    with open(os.path.join(HERE, "report.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
    md = to_markdown(rep)
    with open(os.path.join(HERE, "report.md"), "w", encoding="utf-8") as fh:
        fh.write(md + "\n")
    print(md)
    if "--strict" in sys.argv and rep["summary"]["passed"] != rep["summary"]["scenarios"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
