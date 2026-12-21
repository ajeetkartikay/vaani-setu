# GST Saathi evaluation report

**14/14 scenarios passed, 59/59 checks.**

| Scenario | Demo case | Turns | Final | Result | p50 ms | Est. cost ₹ |
|---|---|---|---|---|---|---|
| D1_changed_fact | changed fact | 12 | REQUIRED | PASS | 0.33 | 5.803 |
| D2_missing_document | missing document | 10 | REQUIRED | PASS | 0.25 | 5.233 |
| D3_ambiguous_rule | ambiguous rule | 10 | AMBIGUOUS | PASS | 0.35 | 4.5 |
| D4_fails_requirement | fails a requirement | 13 | REQUIRED | PASS | 0.29 | 5.914 |
| D5_needs_human | needs a human | 5 | ESCALATE | PASS | 0.24 | 2.563 |
| X1_otp_and_filing_refusals |  | 4 | INCOMPLETE | PASS | 0.3 | 3.899 |
| X2_telangana_20_lakh |  | 9 | REQUIRED | PASS | 0.26 | 4.73 |
| X3_manipur_10_lakh |  | 4 | REQUIRED | PASS | 0.23 | 2.329 |
| X4_ecommerce_intrastate_exempt |  | 4 | NOT_REQUIRED | PASS | 0.25 | 2.606 |
| X5_notice_escalates |  | 1 | ESCALATE | PASS | 0.31 | 1.371 |
| X6_question_mid_flow |  | 1 | None | PASS | 0.91 | 1.663 |
| X7_pan_masala_loses_40l |  | 4 | REQUIRED | PASS | 0.27 | 2.491 |
| X8_unseen_phrasing_dedh_crore |  | 5 | ESCALATE | PASS | 0.23 | 2.552 |
| X9_partnership_out_of_scope |  | 1 | ESCALATE | PASS | 0.31 | 1.399 |

## Latency

Server-side turn time (understanding + rules + retrieval + reply), no network: p50 0.26 ms, p95 0.69 ms, max 4.19 ms.

End-to-end voice latency per turn adds speech services. Budget used in the demo:

| Stage | Budget | Notes |
|---|---|---|
| Browser speech recognition / Sarvam STT | 0.6 to 1.5 s | Sarvam REST call for a 3 to 5 s clip |
| GST Saathi engine | < 5 ms | measured above |
| Optional LLM (extraction fallback or plain-language rephrase) | 0 to 5 s, hard timeout 5 s | off by default; rules answer if it times out |
| Sarvam TTS / browser speech | 0.4 to 1.2 s | reply is short; browser voice is the free fallback |

## Cost per session (estimate)

Prices used: STT ₹29.4/hour, TTS ₹30.0/10K characters, LLM ₹10.0/₹25.0 per 1M input/output tokens (Sarvam AI pay-as-you-go price list (Saaras STT, Bulbul v3 TTS, sarvam-105b), https://docs.sarvam.ai/api/getting-started/pricing, read 2026-12-21).

Average for a full conversation: **₹3.875** with Sarvam speech both ways and the LLM off. Using the browser's free speech recognition and voice makes the marginal cost close to zero; the rules engine and retrieval run on the server's CPU with no per-call fee.

User speech time is estimated at 2.2 words per second from the scripted turns; TTS characters are counted exactly.
