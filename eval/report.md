# Vaani Setu evaluation report

**20/20 scenarios passed, 89/89 checks.**

| Scenario | Demo case | Turns | Final | Result | p50 ms | Est. cost ₹ |
|---|---|---|---|---|---|---|
| D1_changed_fact | changed fact | 18 | REQUIRED | PASS | 0.44 | 8.39 |
| D2_missing_document | missing document | 11 | REQUIRED | PASS | 0.42 | 5.943 |
| D3_ambiguous_condition | ambiguous condition | 9 | AMBIGUOUS | PASS | 0.36 | 3.432 |
| D4_fails_requirement | fails a requirement | 14 | REQUIRED | PASS | 0.37 | 5.847 |
| D5_needs_human | needs an official or a human | 7 | ESCALATE | PASS | 0.38 | 2.933 |
| R1_refuse_otp_and_filing | refusal (bonus) | 4 | INCOMPLETE | PASS | 0.42 | 3.905 |
| X1_past_liability |  | 6 | ESCALATE | PASS | 0.35 | 2.746 |
| X2_mixed_supply_ambiguous |  | 11 | AMBIGUOUS | PASS | 0.42 | 4.935 |
| X3_telangana_20_lakh |  | 10 | REQUIRED | PASS | 0.38 | 5.543 |
| X4_manipur_10_lakh |  | 5 | REQUIRED | PASS | 0.36 | 2.549 |
| X5_ecommerce_intrastate_exempt |  | 6 | NOT_REQUIRED | PASS | 0.37 | 2.983 |
| X6_notice_escalates |  | 1 | ESCALATE | PASS | 0.51 | 1.374 |
| X7_question_mid_flow |  | 1 | None | PASS | 0.88 | 1.666 |
| X8_pan_masala_loses_40l |  | 5 | REQUIRED | PASS | 0.38 | 2.711 |
| X9_unseen_dedh_crore |  | 6 | ESCALATE | PASS | 0.38 | 2.735 |
| X10_partnership_out_of_scope |  | 1 | ESCALATE | PASS | 0.39 | 1.399 |
| X11_exempt_only |  | 1 | None | PASS | 0.49 | 1.068 |
| X12_family_premises_docs |  | 11 | REQUIRED | PASS | 0.39 | 5.589 |
| X13_rule14b_warehouse |  | 4 | ESCALATE | PASS | 0.37 | 2.258 |
| X14_no_agreement |  | 12 | REQUIRED | PASS | 0.41 | 6.541 |

## Latency

Server-side turn time (understanding + rules + retrieval + reply), no network: p50 0.38 ms, p95 0.6 ms, max 3.55 ms.

End-to-end voice latency per turn adds speech services. Budget used in the demo:

| Stage | Budget | Notes |
|---|---|---|
| Browser speech recognition / Sarvam STT | 0.6 to 1.5 s | Sarvam REST call for a 3 to 5 s clip |
| Vaani Setu engine | < 5 ms | measured above |
| Optional LLM (extraction fallback or plain-language rephrase) | 0 to 5 s, hard timeout 5 s | off by default; rules answer if it times out |
| Sarvam TTS / browser speech | 0.4 to 1.2 s | reply is short; browser voice is the free fallback |

## Cost per session (estimate)

Prices used: STT ₹29.4/hour, TTS ₹30.0/10K characters, LLM ₹10.0/₹25.0 per 1M input/output tokens (Sarvam AI pay-as-you-go price list (Saaras STT, Bulbul v3 TTS, sarvam-105b), https://docs.sarvam.ai/api/getting-started/pricing, read 2026-12-21).

Average for a full conversation: **₹4.315** with Sarvam speech both ways and the LLM off. Using the browser's free speech recognition and voice makes the marginal cost close to zero; the rules engine and retrieval run on the server's CPU with no per-call fee.

User speech time is estimated at 2.2 words per second from the scripted turns; TTS characters are counted exactly.
