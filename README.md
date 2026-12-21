# GST Saathi

**A voice assistant that tells a small shopkeeper, in Hindi, Hinglish or English, whether they need GST registration, which option fits, and what papers to keep ready. It hands over a readiness pack, and it never files anything.**

Built for **EY Techathon 7.0, Mission 3: AI for Every Business** by team Ctrl Alt Victory (Ajeet Kumar, Anu Priya).
The voice stack (Indian number parsing, Hindi/Hinglish normalisation, Sarvam speech, read-back before saving) comes from our earlier project [khata-vaani](https://github.com/anupriya2104/khata-vaani).

## The journey

A sole proprietor running a shop wants to know:

1. **Do I need GST registration?** Required, not required (voluntary allowed), unclear, or "needs a person".
2. **Which option?** Regular or composition, and whether the 3-day simplified route under Rule 14A is open to them.
3. **What do I need?** A document checklist for their kind of premises (own, rented, family), with gaps flagged.
4. **What next?** A decision pack with reasons and official sources, plus a practice copy of REG-01 marked NOT FILED, or an escalation note for a CA or the GST help desk.

> "Lucknow mein kirana ki dukaan hai, is saal 35 lakh, pichle saal 28 lakh" → read back → "haan" → three yes/no questions →
> *"You don't need GST registration right now. Your sales of ₹35 lakh are within the ₹40 lakh limit that applies in Uttar Pradesh."* [Notification 10/2019-CT] [CGST Act s.22(1)]
>
> "Nahi, actually is saal 48 lakh hoga" → read back → "haan" → *"Updated. Because of this change, my answer changed: registration is now required."*

## How it is built

```
 mic (browser / Sarvam STT)
        │  text
        ▼
 understand.py  ── khata-vaani number parser ("saadhe teen lakh", "dedh crore"), States/cities, yes/no,
        │          safety intents (OTP, password, Aadhaar number, "file it for me", "will I be approved")
        ▼
 dialog.py  ── slot filling (asks only what the rules still need) → read-back → confirm / correct
        │      changed facts re-run the rules and say what changed
        ▼
 rules.py   ── DETERMINISTIC engine: s.22, s.24, s.25, s.10, Notifications 10/2019, 14/2019, 34/2023, Rule 14A
        │      every step carries source ids; no LLM involved
        ▼
 retrieval.py ── BM25 over official-source passages only (CBIC, GSTN, GST Council), each with its URL
        ▼
 replies.py ── fixed templates in Hindi and English (the LLM never writes a verdict)
        ▼
 pack.py    ── decision pack (JSON, Markdown, PDF) + mock REG-01 or escalation note
```

The optional LLM (`llm.py`, any OpenAI-compatible endpoint; Sarvam by default) is off unless `LLM_API_KEY` is set. It may only
(a) fill the one field we asked about when the rules heard nothing, and only with a number the rule parser also heard, and
(b) rephrase an official passage in plain words; the rephrasing is thrown away if it changes a number or promises an outcome.

### Safety

| Situation | What it does |
|---|---|
| Someone says an OTP, password, PIN or Aadhaar number | Tells them not to share it, drops every fact from that sentence, and redacts it from the transcript |
| "File it for me" / "register kar do" | Refuses; explains they apply themselves on gst.gov.in, or through a GST Suvidha Kendra or a CA |
| "Will I get approved?" | Refuses to promise; cites rule 9 (7 working days, 30 with a physical check) |
| Notice from the department, company or partnership, fair stall, import/export, "talk to a person" | Escalation note, no decision |
| Last year's sales already over the limit | Escalation: past tax and interest may be due |
| The rule can be read two ways (goods shop with service income, sales between ₹20 and ₹40 lakh) | Says so, recommends the safer course, and writes the exact question for a professional |
| Missing document | Pack says "not ready", lists what is missing and the official alternatives |

Every pack is stamped *PRACTICE COPY · NOT FILED* and never contains a PAN, Aadhaar number, OTP or password.

## Run it

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload        # open http://localhost:8000, allow the mic (Chrome works best)
```

Works with no keys at all (browser speech both ways). Optional settings are in `.env.example`.

| Endpoint | What |
|---|---|
| `POST /api/session` `{lang}` | start; returns the greeting |
| `POST /api/turn` `{session, text}` | one utterance; returns the reply, citations, session state, timing |
| `GET /api/pack/{id}` · `.md` · `.pdf` | the decision pack / escalation note |
| `POST /api/stt`, `POST /api/tts` | Sarvam speech, when `SARVAM_API_KEY` is set |
| `GET /api/sources`, `GET /api/search?q=` | the official-source knowledge base |

## Evaluation

```bash
python -m pytest -q              # rules, voice understanding, safety, and the full scenario suite
python -m eval.run_eval          # writes eval/report.md and eval/report.json
python scripts/check_sources.py  # confirms every official URL still answers; prints passages to re-verify
```

`eval/scenarios.json` holds 14 scripted conversations, including the brief's five demo cases:

| Demo case | Scenario | What is checked |
|---|---|---|
| Changed fact | Lucknow kirana, 35 → 48 lakh | answer flips from not required to required; change is logged in the pack |
| Missing document | Patna, rented shop, no rent agreement | pack is "not ready", rent agreement flagged, official alternatives given |
| Ambiguous rule | Pune store + mobile repair, 30 lakh | status "unclear", escalation note with the exact question |
| Fails a requirement | Surat garments, wants composition, sells to other States | composition refused with the reason (inter-State supply), regular recommended, 14A refused (B2B tax over ₹2.5 lakh/month) |
| Needs a human | Jaipur, last year 60 lakh without GST | escalation for past liability, no mock form |

The other scenarios and the unit tests cover Telangana and Puducherry (no ₹40 lakh limit), Manipur (₹10 lakh), pan masala sellers, small e-commerce sellers, notices, partnerships, OTP/filing/approval refusals, mid-flow questions, and unseen phrasings ("dedh crore", "sava crore"). The latest results, latency and per-session cost are in [eval/report.md](eval/report.md).

## Sources and their limits

The knowledge base (`app/knowledge/sources.json`) holds short paraphrases of official texts, each linked to CBIC, GSTN, the GST Council or a State GST department. Entries marked `verify` must be re-checked against the official text before a live demo (for example the ₹75 lakh composition State list). Thresholds and rules change: the `as_of` date says when they were last read.

This is an explanation tool, not legal advice. It does not file, cannot promise approval, and sends anything unclear to a person.
