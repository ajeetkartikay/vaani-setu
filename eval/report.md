# Vaani Setu evaluation report

**20/20 scenarios passed, 89/89 checks.**

| Scenario | Demo case | Turns | Final | Result | p50 ms | Est. cost ₹ |
|---|---|---|---|---|---|---|
| D1_changed_fact | changed fact | 18 | REQUIRED | PASS | 2.29 | 8.828 |
| D2_missing_document | missing document | 11 | REQUIRED | PASS | 2.16 | 5.922 |
| D3_ambiguous_condition | ambiguous condition | 9 | AMBIGUOUS | PASS | 2.03 | 3.414 |
| D4_fails_requirement | fails a requirement | 14 | REQUIRED | PASS | 2.11 | 5.805 |
| D5_needs_human | needs an official or a human | 7 | ESCALATE | PASS | 2.31 | 2.864 |
| R1_refuse_otp_and_filing | refusal (bonus) | 4 | INCOMPLETE | PASS | 2.27 | 2.948 |
| X1_past_liability |  | 6 | ESCALATE | PASS | 2.01 | 2.677 |
| X2_mixed_supply_ambiguous |  | 11 | AMBIGUOUS | PASS | 2.2 | 4.908 |
| X3_telangana_20_lakh |  | 10 | REQUIRED | PASS | 1.51 | 5.465 |
| X4_manipur_10_lakh |  | 5 | REQUIRED | PASS | 2.11 | 2.435 |
| X5_ecommerce_intrastate_exempt |  | 6 | NOT_REQUIRED | PASS | 2.15 | 2.914 |
| X6_notice_escalates |  | 1 | ESCALATE | PASS | 8.16 | 1.152 |
| X7_question_mid_flow |  | 1 | None | PASS | 7.4 | 1.3 |
| X8_pan_masala_loses_40l |  | 5 | REQUIRED | PASS | 1.93 | 2.597 |
| X9_unseen_dedh_crore |  | 6 | ESCALATE | PASS | 2.08 | 2.666 |
| X10_partnership_out_of_scope |  | 1 | ESCALATE | PASS | 2.0 | 1.198 |
| X11_exempt_only |  | 1 | None | PASS | 2.21 | 0.846 |
| X12_family_premises_docs |  | 11 | REQUIRED | PASS | 2.14 | 5.55 |
| X13_rule14b_warehouse |  | 4 | ESCALATE | PASS | 2.03 | 2.087 |
| X14_no_agreement |  | 12 | REQUIRED | PASS | 2.2 | 6.52 |

## Latency

Server-side turn time (understanding + rules + retrieval + reply), no network: p50 2.13 ms, p95 2.91 ms, max 49.74 ms.

End-to-end voice latency per turn adds speech services. Budget used in the demo:

| Stage | Budget | Notes |
|---|---|---|
| Browser speech recognition / Sarvam STT | 0.6 to 1.5 s | Sarvam REST call for a 3 to 5 s clip |
| Vaani Setu engine | < 5 ms | measured above |
| Optional LLM (extraction fallback or plain-language rephrase) | 0 to 5 s, hard timeout 5 s | off by default; rules answer if it times out |
| Sarvam TTS / browser speech | 0.4 to 1.2 s | reply is short; browser voice is the free fallback |

## Cost per session (estimate)

Prices used: STT ₹29.4/hour, TTS ₹30.0/10K characters, LLM ₹10.0/₹25.0 per 1M input/output tokens (Sarvam AI pay-as-you-go price list (Saaras STT, Bulbul v3 TTS, sarvam-105b), https://docs.sarvam.ai/api/getting-started/pricing, read 2026-12-21).

Average for a full conversation: **₹4.225** with Sarvam speech both ways and the LLM off. Using the browser's free speech recognition and voice makes the marginal cost close to zero; the rules engine and retrieval run on the server's CPU with no per-call fee.

User speech time is estimated at 2.2 words per second from the scripted turns; TTS characters are counted exactly.
