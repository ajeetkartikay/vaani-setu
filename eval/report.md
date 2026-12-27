# Vaani Setu evaluation report

**20/20 scenarios passed, 89/89 checks.**

| Scenario | Demo case | Turns | Final | Result | p50 ms | Est. cost ₹ |
|---|---|---|---|---|---|---|
| D1_changed_fact | changed fact | 18 | REQUIRED | PASS | 3.49 | 8.879 |
| D2_missing_document | missing document | 11 | REQUIRED | PASS | 3.83 | 5.886 |
| D3_ambiguous_condition | ambiguous condition | 9 | AMBIGUOUS | PASS | 3.09 | 3.414 |
| D4_fails_requirement | fails a requirement | 14 | REQUIRED | PASS | 1.55 | 5.856 |
| D5_needs_human | needs an official or a human | 7 | ESCALATE | PASS | 2.29 | 2.864 |
| R1_refuse_otp_and_filing | refusal (bonus) | 4 | INCOMPLETE | PASS | 2.19 | 2.948 |
| X1_past_liability |  | 6 | ESCALATE | PASS | 2.88 | 2.677 |
| X2_mixed_supply_ambiguous |  | 11 | AMBIGUOUS | PASS | 2.11 | 4.881 |
| X3_telangana_20_lakh |  | 10 | REQUIRED | PASS | 1.97 | 5.507 |
| X4_manipur_10_lakh |  | 5 | REQUIRED | PASS | 2.19 | 2.435 |
| X5_ecommerce_intrastate_exempt |  | 6 | NOT_REQUIRED | PASS | 3.37 | 2.914 |
| X6_notice_escalates |  | 1 | ESCALATE | PASS | 3.87 | 1.152 |
| X7_question_mid_flow |  | 1 | None | PASS | 6.29 | 1.3 |
| X8_pan_masala_loses_40l |  | 5 | REQUIRED | PASS | 1.54 | 2.597 |
| X9_unseen_dedh_crore |  | 6 | ESCALATE | PASS | 2.07 | 2.666 |
| X10_partnership_out_of_scope |  | 1 | ESCALATE | PASS | 2.43 | 1.198 |
| X11_exempt_only |  | 1 | None | PASS | 2.67 | 0.846 |
| X12_family_premises_docs |  | 11 | REQUIRED | PASS | 2.95 | 5.55 |
| X13_rule14b_warehouse |  | 4 | ESCALATE | PASS | 2.75 | 2.087 |
| X14_no_agreement |  | 12 | REQUIRED | PASS | 2.38 | 6.484 |

## Latency

Server-side turn time (understanding + rules + retrieval + reply), no network: p50 2.28 ms, p95 9.08 ms, max 69.02 ms.

End-to-end voice latency per turn adds speech services. Budget used in the demo:

| Stage | Budget | Notes |
|---|---|---|
| Browser speech recognition / Sarvam STT | 0.6 to 1.5 s | Sarvam REST call for a 3 to 5 s clip |
| Vaani Setu engine | < 10 ms | measured above |
| Optional LLM (extraction fallback or plain-language rephrase) | 0 to 5 s, hard timeout 5 s | off by default; rules answer if it times out |
| Sarvam TTS / browser speech | 0.4 to 1.2 s | reply is short; browser voice is the free fallback |

## Cost per session (estimate)

Prices used: STT ₹29.4/hour, TTS ₹30.0/10K characters, LLM ₹10.0/₹25.0 per 1M input/output tokens (Sarvam AI pay-as-you-go price list (Saaras STT, Bulbul v3 TTS, sarvam-105b), https://docs.sarvam.ai/api/getting-started/pricing, read 2026-12-21).

Average for a full conversation: **₹4.228** with Sarvam speech both ways and the LLM off. Using the browser's free speech recognition and voice makes the marginal cost close to zero; the rules engine and retrieval run on the server's CPU with no per-call fee.

User speech time is estimated at 2.2 words per second from the scripted turns; TTS characters are counted exactly.
