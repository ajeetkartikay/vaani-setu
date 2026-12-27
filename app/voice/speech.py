"""Server-side speech through Sarvam AI (when a key is set; the browser's own recognition is the backup).

STT: POST https://api.sarvam.ai/speech-to-text  (multipart, <=30 s). Recordings are passed on and not kept here.
TTS: POST https://api.sarvam.ai/text-to-speech  (JSON, returns base64 WAV in `audios`)
Model names are configurable because Sarvam versions them (saaras:v4, bulbul:v3/v4-flash).
"""
from __future__ import annotations

import base64
import json
import os
import re
import time
from functools import lru_cache
from urllib.parse import urlparse

import httpx

from .. import llm

SARVAM_BASE = "https://api.sarvam.ai"
LANG_CODES = {"hi": "hi-IN", "en": "en-IN", "ta": "ta-IN", "mr": "mr-IN", "bn": "bn-IN"}


class KeyNotSet(RuntimeError):
    pass


def _find_key() -> str:
    """SARVAM_API_KEY, or the language model's key when that is a Sarvam key too (one account, one key)."""
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key and urlparse(llm.config()["base"]).hostname == "api.sarvam.ai":
        key = os.environ.get("LLM_API_KEY", "").strip()
    return key


def _key() -> str:
    k = _find_key()
    if not k:
        raise KeyNotSet("no Sarvam key set")
    return k


def stt_enabled() -> bool:
    """Sarvam listens wherever its key is set, unless SARVAM_STT=off. The browser's own recognition is the backup."""
    return bool(_find_key()) and os.environ.get("SARVAM_STT", "on").lower() not in ("off", "false", "0", "no") and time.time() >= _refused["until"]


def tts_enabled() -> bool:
    return bool(_find_key()) and os.environ.get("SARVAM_TTS", "off").lower() in ("on", "true", "1", "yes")


MAX_AUDIO = 1_000_000                                     # 30 seconds of 16 kHz sound, the most the service takes
DAILY = int(os.environ.get("STT_DAILY_CALLS", "1500"))    # what one day may cost, whoever visits
_used = {"day": "", "n": 0}
_refused = {"until": 0.0}          # no credit left, or a wrong key: asking again at once cannot help, so pages go straight to the browser's ear


def _spend() -> None:
    day = time.strftime("%Y-%m-%d")
    if _used["day"] != day:
        _used.update(day=day, n=0)
    if _used["n"] >= DAILY:
        raise RuntimeError("daily speech limit reached")
    _used["n"] += 1


# Names and addresses come back in English letters, as the form needs them; everything else with its digits as digits.
MODES = {"name": "translit", "text": "translit", "road": "translit"}
# Told that the language is Hindi, Sarvam still writes English sentences well; left to guess, it hears a plain "हाँ" as "Ah" and may
# answer in another script. So the guess is kept only for names, addresses and email, and for talking with the English screens.
HINDI = {"yesno", "choice", "number", "date"}
OTHER_SCRIPT = re.compile(r"[\u0600-\u06ff\u0980-\u0dff]")
TERMS = {"date": ["आज", "कल", "परसों", "today", "yesterday", "days ago", "दिन पहले"],
         "road": ["Station Road", "Main Road", "Boring Road", "Gandhi Road", "Gali", "Marg", "Chowk", "Bazar", "Nagar", "Colony"],
         "email": ["gmail.com", "yahoo.com", "outlook.com", "at the rate", "at", "dot com", "dot in", "underscore"],
         "chat": ["Bihar", "Uttar Pradesh", "Delhi", "Maharashtra", "Jharkhand", "Madhya Pradesh", "West Bengal", "GST", "turnover", "lakh", "crore", "composition", "regular", "kirana",
                  "goods", "services", "Amazon", "Flipkart", "Meesho", "rent agreement", "bijli bill", "Aadhaar", "PAN card"]}


def clean_terms(kind: str, terms: str) -> list[str]:
    """Words to listen for: the ones for this kind of answer, then what the page sent (State or district names)."""
    try:
        sent = [x.strip() for x in json.loads(terms or "[]") if isinstance(x, str)]
    except (ValueError, TypeError):
        sent = []
    return list(dict.fromkeys(x for x in [*sent, *TERMS.get(kind, [])] if 1 < len(x) <= 64))[:50]


def transcribe(audio: bytes, kind: str = "chat", terms: str = "[]", lang: str = "") -> dict:
    if not audio or len(audio) > MAX_AUDIO:
        raise ValueError("no sound, or more than 30 seconds of it")
    _spend()
    model = os.environ.get("SARVAM_STT_MODEL", "saaras:v4").strip()
    data = {"model": model, "mode": MODES.get(kind, "codemix"), "language_code": "hi-IN" if kind in HINDI or (kind == "chat" and lang == "hi") else "unknown"}
    words = clean_terms(kind, terms)
    if words and model == "saaras:v4":
        data["keyterms"] = json.dumps(words, ensure_ascii=False)
    j = _ask(audio, data)
    if data["language_code"] == "unknown" and OTHER_SCRIPT.search(j.get("transcript") or ""):
        _spend()
        j = _ask(audio, {**data, "language_code": "hi-IN"})
    code = (j.get("language_code") or "").split("-")[0] or None
    return {"transcript": j.get("transcript") or "", "language": code if code in LANG_CODES else None}


def _ask(audio: bytes, data: dict) -> dict:
    for wait in (0.6, 0):          # too many requests in one moment, or a short hiccup: one more try
        r = _client().post(f"{SARVAM_BASE}/speech-to-text", headers={"api-subscription-key": _key()}, data=data, files={"file": ("a.wav", audio, "audio/wav")})
        if r.status_code not in (429, 503) or not wait:
            break
        time.sleep(wait)
    if r.status_code in (401, 402, 403):
        _refused["until"] = time.time() + 10 * 60
    if r.status_code >= 400:
        raise RuntimeError(f"Sarvam STT error {r.status_code}")
    return r.json()


@lru_cache(maxsize=1)
def _client() -> httpx.Client:
    return httpx.Client(timeout=7)                        # kept open: a new connection for each answer costs time


def synthesize(text: str, lang: str) -> bytes:
    body = {"text": text[:2500], "language_code": LANG_CODES.get(lang, "hi-IN"),
            "model": os.environ.get("SARVAM_TTS_MODEL", "bulbul:v3")}
    speaker = os.environ.get("SARVAM_TTS_SPEAKER", "").strip()
    if speaker:
        body["speaker"] = speaker
    with httpx.Client(timeout=30) as client:
        r = client.post(f"{SARVAM_BASE}/text-to-speech",
                        headers={"api-subscription-key": _key(), "Content-Type": "application/json"}, json=body)
    if r.status_code >= 400:
        raise RuntimeError(f"Sarvam TTS error {r.status_code}: {r.text[:300]}")
    audios = r.json().get("audios") or []
    return base64.b64decode("".join(audios)) if audios else b""
