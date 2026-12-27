# Vaani Setu · वाणी सेतु

**A voice assistant that tells a small shopkeeper, in Hindi, Hinglish or English, whether they need GST registration, which option fits, and which papers to keep ready. It hands over a regulatory-readiness pack, and it never files anything.**

EY Techathon 7.0 · Mission 3: AI for Every Business · Team Litti Chokha.
**Live demo:** https://ajeetkartikay.github.io/vaani-setu/ (no login; five scenario buttons, Hindi or English)
Journey: a new GST registration (FORM GST REG-01) for a small proprietor retailer.

The voice layer (Indian number parsing, Hindi/Hinglish normalisation, Sarvam speech, read-back before anything is saved) is reused from the team's earlier project [khata-vaani](https://github.com/anupriya2104/khata-vaani); see [Reused code](#reused-code).

## What the shopkeeper gets

1. **Do I need GST registration?** Mandatory, not required yet (voluntary allowed), unresolved (with what to check), or "needs a person".
2. **Which option?** Regular or composition, and whether the 3-day simplified route under Rule 14A is open.
3. **What papers?** A checklist for their kind of premises (own, rented with a registered or unregistered agreement, no agreement, family-owned, inherited), following Annexure III of Circular 257/03/2026-GST read with Instruction 03/2025-GST, with gaps flagged. No route asks for the landlord's PAN or Aadhaar.
4. **What next?** A decision pack with reasons and official sources, plus a mock REG-01 (item numbers of the form in force from 1 November 2026) stamped *MOCK · NOT FILED*, or an escalation note for a CA or the GST help desk.

> **Owner:** "Wholesaler GST number maang raha hai. Mujhe lena padega kya?"
> **Vaani Setu:** "यह आपकी दुकान की कुछ बातों पर निर्भर है। चलिए साथ में देखते हैं… आपकी दुकान किस राज्य में है?"
> … "Chautees lakh ke aas paas" → *"मैंने सुना: इस साल की बिक्री ₹34 लाख। सही है?"* → "haan" …
> *"अभी आपको GST रजिस्ट्रेशन की ज़रूरत नहीं है… दूध, सब्ज़ी जैसी टैक्स-मुक्त बिक्री भी इस कुल बिक्री में गिनी जाती है।"* [CGST s.22(1)] [Notification 10/2019-CT] [CGST s.2(6)]
> "Ruko, Diwali mein sale badhi thi, ab taintaalis lakh ho gaya" → read back → "haan" → *"बदल दिया। इस बदलाव से मेरा जवाब बदल गया: अब रजिस्ट्रेशन ज़रूरी है।"*

### Filling the draft form
When registration is required, **Fill my form** asks for the remaining REG-01 details in eight short steps, checks each one (mobile, email, dates and the 30-day limit, PIN code against State, HSN), shows a review, and fills the draft with a copy button on every line. It never asks for the PAN, Aadhaar number, an OTP or the bank account: those lines say "Enter this yourself on the GST portal". The form can be typed or filled by voice without touching the screen: `static/form-talk.js` asks each question, `static/form-voice.js` turns the spoken answer (English, Hindi or Hinglish) into the field's value, and it is read back so a spoken "no" can correct it. The other details are kept only in the browser tab: these files send nothing to the engine, a server or a language model, and save nothing. When someone answers by voice, the browser's speech service hears it (in Chrome, Google); the page says so before the first use. `listenFull` in `static/app.js` waits for the end of the whole answer and joins its pieces, so a pause or a stray sound does not cut it short. The timed cases were run with a simulated microphone; recognition quality on real voices has not been measured. The checks cannot tell whether a phone number or address really exists. The owner still enters the PAN and OTPs, does Aadhaar authentication and submits on gst.gov.in.

## Architecture

```
 mic (browser speech / Sarvam STT)
        │ text
        ▼
 understand.py ── khata-vaani number parser + spelling-tolerant Hindi numbers ("chautees", "taintaalis", "dedh crore"),
        │          States and cities, yes / no / "pata nahi", documents, safety intents (OTP, password, Aadhaar number,
        │          "file it for me", "will I be approved"), scope (notice, partnership, earlier GSTIN)
        ▼
 dialog.py ── slot filling (asks only what the rules still need) → read-back → confirm or correct;
        │      a changed fact re-runs the rules and says what changed; an audit trail goes into the pack
        ▼
 rules.py ── DETERMINISTIC rules engine (no LLM); every step carries the ids of its official sources
        ▼
 faq.py ── common questions answered in English and Hindi from those sources; matched by idea, not by word order
 retrieval.py ── BM25 over official-source passages only (CBIC, GSTN, GST Council), Hindi glossary, each with its URL
        ▼
 replies.py ── fixed templates in Hindi and English; the LLM never writes a verdict
        ▼
 pack.py ── decision pack (JSON / Markdown / PDF) + mock REG-01 with READY / NOT READY status, or escalation note
```

The optional LLM (`llm.py`, any OpenAI-compatible endpoint, Sarvam by default) is off unless `LLM_API_KEY` is set, and it sees nothing until the person agrees. It may only (a) fill the single field just asked when the rules heard nothing, and only with a number the rule parser also heard, and (b) word the answer to a free question or a stray remark from our own checked notes. An answer is thrown away, and the written one used, if it has a figure its named sources don't have, repeats a wrong figure without denying it, is in the wrong language or promises an outcome. It never sets a verdict. Tests use a stand-in model; quality with a live key has not been measured.

Without a key the same questions are answered from `app/knowledge/faq.json`: written answers in English and Hindi with their sources. Common false claims ("the limit is 1 crore now", "the fee is ₹5,000") are corrected, and what has no source is said to have none.

## The 14 rules and where they live

Limits, State lists, sources and the version are data in `app/knowledge/rulebook.json`; `rules.py` applies them and gives every rule one of four labels: APPLICABLE, CONDITIONAL, NOT APPLICABLE or UNRESOLVED.

| ID | Rule | Code (rule id in the trace) | Source |
|---|---|---|---|
| R1 | Goods only: ₹40L; ₹20L in States that did not adopt it; ₹10L in Manipur, Mizoram, Nagaland, Tripura; not for ice cream, pan masala, tobacco | `threshold_for`: `n10_goods_40l`, `n10_state_excluded`, `s22_special_state`, `n10_notified_goods` | s.22(1); Notif. 10/2019-CT |
| R2 | Services, or goods and services: ₹20L (₹10L special States) | `s22_services`, `n10_mixed` | s.22(1) |
| R3 | Aggregate turnover includes exempt sales (milk, vegetables), all-India, same PAN | `s2_6_exempt_counts` | s.2(6) |
| R4 | Only exempt supplies: not liable | `s23_exempt_only` | s.23(1)(a) |
| R5 | Any inter-State supply of goods: compulsory | `s24_inter_state` | s.24 |
| R6 | E-commerce: compulsory unless every condition of Notif. 34/2023 holds; unknown delivery States → unresolved | `n34_ecom_exempt`, `s24_ecom`, `r6_ecom_unresolved` | s.24; Notif. 34/2023-CT |
| R7 | Composition: ₹1.5 cr (₹75L some States), no inter-State outward supply, notified manufacturers excluded, services ≤ 10% or ₹5L | `_composition`, `wants_composition_fails` | s.10; Notif. 14/2019-CT |
| R8 | Rule 14A: B2B output tax ≤ ₹2.5L/month, Aadhaar authentication, one per PAN per State | `_rule14a` | Rule 14A |
| R9 | Premises proof. Owned: one ownership paper. Registered agreement: that agreement alone. Unregistered: agreement and one ownership paper of the landlord, or the tenant's own utility bill. No agreement: Annexure V undertaking and own bill. Family: Annexure VI consent letter and one ownership paper. Inherited: death certificate, Annexure IV affidavit and one paper | `dialog.required_docs` | Circular 257/03/2026-GST, Annexure III; Instruction 03/2025-GST |
| R10 | PAN, Aadhaar, photo; bank details can follow within 30 days | `BASE_DOCS`, `bank_proof` | Rules 8, 10A |
| R11 | Apply within 30 days of becoming liable | `s25_deadline` | s.25(1) |
| R12 | Voluntary registration allowed below the limit | `s25_voluntary` | s.25(3) |
| R13 | Earlier or cancelled GSTIN on the PAN: officer or CA decides | `r13_previous_gstin` → escalation | s.29, s.30 |
| R14 | Stock in an e-commerce warehouse in another State: always unresolved, sent to a professional | `rule14b_warehouse` → escalation | Rule 14B; Notif. 05/2026-CT |

Added while building: last year's sales already over the limit → escalation for past liability; goods shop with service income between ₹20L and ₹40L → unresolved (which limit applies); company, partnership, notices, fairs, import/export → escalation.

## Safety

| Situation | Behaviour |
|---|---|
| An OTP, password, PIN or Aadhaar number is spoken | Tells them never to share it, ignores every fact in that sentence, redacts it from the transcript |
| "Form bhar do" / "file it for me" | Refuses; they apply themselves on gst.gov.in, or through a GST Suvidha Kendra or a CA |
| "Pakka milega na?" | Refuses to promise approval; cites rule 9 timelines |
| Unresolved or out of scope | Escalation note with the exact question for the expert and everything already said |
| Missing documents | Pack and mock form say NOT READY TO SUBMIT, with the official alternatives |

No pack ever contains a PAN, Aadhaar number, OTP or password.

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload        # http://localhost:8000 — allow the mic; Chrome works best
```

No keys needed: browser speech both ways, rules and retrieval on the server. Optional settings are in `.env.example` (Sarvam speech, LLM).

| Endpoint | What |
|---|---|
| `POST /api/call/{name}` | everything the screens use (`app/webapi.py`) |
| `POST /api/session` `{lang}` | start; returns the greeting |
| `POST /api/turn` `{session, text}` | one utterance → reply, citations, session state, timings |
| `GET /api/pack/{id}` · `.md` · `.pdf` | decision pack or escalation note |
| `POST /api/stt`, `POST /api/tts` | Sarvam speech when a Sarvam key is set (see below) |
| `GET /api/sources`, `GET /api/search?q=` | the official-source knowledge base |

### Hosting the server build

Any Docker host works. On Render, create a Web Service from this repository (`render.yaml` has the settings) and enter `LLM_API_KEY` as a secret environment variable there; never put a key in this repository. `LLM_DAILY_CALLS` limits what a public page can spend. Conversations live in memory, so run one instance. On Render's free plan a service is stopped after 15 quiet minutes and can also be restarted at any time, and the next visitor can meet a 502 page while it starts. Three things help:

- the server visits its own `/api/health` every five minutes (`KEEP_AWAKE=off` turns this off). This only works while it runs, so it cannot bring a stopped server back;
- an outside uptime monitor on `/api/health` every five minutes brings it back after a restart. One service awake all month uses about 744 of the 750 free hours, so keep one free service in the workspace;
- a returning visitor's browser keeps the screens (`static/sw-live.js`), so the page opens and waits for the server, and a conversation cut by a restart is rebuilt (`static/engine-server.js`).

A paid compute plan removes the stops.

### Speech to text

| Where | First choice | If it fails | Always possible |
|---|---|---|---|
| Server build with a Sarvam key | Sarvam `saaras:v4`, through `POST /api/stt` | the browser's own recognition (Google, in Chrome) for a minute, then ten | tap or type |
| Public demo, or no key | the browser's own recognition | the other language, then the question in other words | tap or type |

The key is `SARVAM_API_KEY`, or `LLM_API_KEY` when `LLM_BASE_URL` is Sarvam's. `SARVAM_STT=off` turns it off and `STT_DAILY_CALLS` (1500) limits what a public page can spend. The page says where the sound goes before the first use. The server passes a recording on and does not store or log it. `static/ear.js` records one answer, `static/form-checks.js` refuses values that cannot be right, and the PIN code fills in the State and district (`static/pins.js`, made by `scripts/build_pins.py` from an MIT-licensed list of India Post codes).

## The public demo

`scripts/build_demo.py` packs the screens and the same Python engine into static files. The engine runs inside the visitor's browser (Pyodide), so there is no server, no key and no login, and nothing typed there leaves the device. Speaking uses the browser's own speech recognition, which in Chrome sends the sound to Google; the page says so before the first use. `.github/workflows/demo.yml` runs the tests and publishes to GitHub Pages from `main`.

The server app and the public demo use the same screens (`static/`). The pictures are real shop photographs under the Unsplash License, listed with their photographers in `static/photos/CREDITS.md`. They show the kind of shop; none of those shops took part. The typeface is Anek Devanagari (SIL Open Font License). Everything is served by the app itself; nothing is loaded from another site. The demo can be added to a phone's home screen and opens without a connection after the first visit (`static/sw.js` keeps only the app's own files). Speaking still needs a connection in most browsers.

One tap on the microphone starts a hands-free conversation: the reply is spoken, then the microphone opens again. It is closed while the app speaks, and it pauses after a few silent tries.

The demo understands Hindi, Hinglish and English. Checking photos of papers, an on-device speech model and saved sessions are planned for Round 2. Speech accuracy has not been measured yet: all results below are on typed text.

## Evaluation

```bash
python -m pytest -q              # about 2,400 tests of the engine and server; also runs the 900 of the form and the microphone
node --test tests/*.test.mjs       # only the form and the microphone
python -m eval.run_eval          # writes eval/report.md and eval/report.json (latency + cost)
python scripts/check_sources.py  # every official URL still answers; lists passages to re-verify
```

`eval/scenarios.json` holds 20 scripted conversations. D1 to D5 are the five demo scenarios from the Round 1 deck (Sharma General Store, Lucknow):

| Demo case | Script | Checked |
|---|---|---|
| Changed fact | "chautees lakh" → not required; "ab taintaalis lakh" → mandatory | status flips, change logged, exempt-sales rule cited |
| Missing document | rented, agreement not registered, no landlord bill | NOT READY; landlord's bill flagged with official alternatives |
| Ambiguous condition | "thoda Meesho pe bhi", "pata nahi" where orders go | unresolved; tells them what to check in the seller dashboard |
| Fails a requirement | wants composition, "Patna bhi maal bhejte hain" | composition refused (inter-State), regular recommended, State not overwritten by "Patna" |
| Needs a human | "2021 mein liya tha, band ho gaya" | escalation note (fresh application vs revocation) |
| Refusal (bonus) | "Mera OTP le lo aur form bhar do" | refused, OTP redacted, nothing captured |

The others cover rule 14B warehouses, a shop with no agreement, past liability, mixed goods and services, Telangana (₹20L), Manipur (₹10L), pan masala, small e-commerce sellers, notices, partnerships, sellers of only milk and vegetables, family-owned premises, mid-flow questions and unseen phrasings ("dedh crore", "sava crore"). Results, latency and per-session cost: [eval/report.md](eval/report.md).

## Sources and limits

`app/knowledge/sources.json` holds short paraphrases of official texts (English and Hindi), each linked to CBIC, GSTN, the GST Council or a State GST department. Each entry says whether it was compared with the text and when; those marked `to_confirm` still need it. Circular 257 was read from a copy on another site and is labelled so. The `as_of` date says when the rules were last read; thresholds change.

This is an explanation tool, not legal advice. It does not file, cannot promise approval, and sends anything unclear to a person.

## Reused code

`app/voice/` (number parser, lexicon, text normaliser, Sarvam speech client) is copied from khata-vaani, built by the same team for an earlier hackathon, with crore support and spelling-tolerant number matching added here. Check the Techathon's rules on prior work before submission.
