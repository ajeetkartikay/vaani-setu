"""Optional LLM, through any OpenAI-compatible endpoint (Sarvam, Gemini, Groq, OpenAI, ...). Off unless LLM_API_KEY is set.

The LLM is kept away from decisions:
  * extract(): only fills the ONE slot we asked about, and only with a value the rule parser also heard
    (numbers) or from a closed set (State, goods/services, yes/no). Everything still goes through read-back.
  * explain(): may rephrase an official passage in plain language for the shopkeeper. The rephrasing is
    rejected (template used instead) if it drops or invents a number, or uses words that promise an outcome.
  * Errors and timeouts fall back to the rules silently.
"""
from __future__ import annotations

import json
import os
import re
import time

from .rules import STATES

FORBIDDEN = re.compile(r"(?i)\b(approved|guarantee[d]?|definitely|100%|share (your|the) otp|tell me (your|the) (otp|password))\b"
                       r"|पक्का|गारंटी|मंज़ूर हो जाएगा")


def config() -> dict:
    return {"base": os.environ.get("LLM_BASE_URL", "https://api.sarvam.ai/v1").rstrip("/"),
            "key": os.environ.get("LLM_API_KEY", "").strip(),
            "model": os.environ.get("LLM_MODEL", "sarvam-105b-conversations").strip(),
            "timeout": float(os.environ.get("LLM_TIMEOUT", "5"))}


def enabled() -> bool:
    return bool(config()["key"])


def _chat(system: str, user: str, max_tokens: int = 300) -> tuple[str | None, dict]:
    cfg = config()
    headers = {"Authorization": f"Bearer {cfg['key']}", "Content-Type": "application/json"}
    if "sarvam.ai" in cfg["base"]:
        headers["api-subscription-key"] = cfg["key"]
    body = {"model": cfg["model"], "temperature": 0, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    t0 = time.perf_counter()
    try:
        import httpx        # imported here: the browser build of the demo has no network client
        with httpx.Client(timeout=cfg["timeout"]) as c:
            r = c.post(f"{cfg['base']}/chat/completions", headers=headers, json=body)
            r.raise_for_status()
            j = r.json()
        usage = j.get("usage") or {}
        content = re.sub(r"<think>.*?</think>", "", j["choices"][0]["message"]["content"] or "", flags=re.S).strip()
        return content, {"ms": round((time.perf_counter() - t0) * 1000, 1), "in": usage.get("prompt_tokens", 0),
                         "out": usage.get("completion_tokens", 0)}
    except Exception as e:   # noqa: BLE001 - any failure means "use the rules"
        return None, {"ms": round((time.perf_counter() - t0) * 1000, 1), "error": type(e).__name__}


EXTRACT_SYSTEM = """You read ONE sentence from an Indian shopkeeper (Hindi, English or Hinglish) and fill ONE field.
Reply with only JSON: {"value": ...}. Use null if the sentence does not say it. Never guess.
Fields: state (one of the Indian State names in lower case), supply_kind (goods|services|both),
turnover_current / turnover_last / service_income / b2b_monthly_tax (rupees as a number: 45 lakh = 4500000, dedh crore = 15000000),
inter_state / ecommerce / notified_goods / other_reg_same_state / aadhaar_ok (true|false)."""


def extract(text: str, slot: str, heard_numbers: list[float]) -> tuple[dict, dict]:
    content, meta = _chat(EXTRACT_SYSTEM, f"field: {slot}\nsentence: {text}", 60)
    if not content:
        return {}, meta
    m = re.search(r"\{.*\}", content, re.S)
    try:
        v = json.loads(m.group(0))["value"] if m else None
    except (json.JSONDecodeError, KeyError, TypeError):
        v = None
    if v is None:
        return {}, meta
    if slot == "state" and isinstance(v, str) and v.lower() in STATES:
        return {"state": v.lower()}, meta
    if slot == "supply_kind" and v in ("goods", "services", "both"):
        return {"supply_kind": v}, meta
    if slot in ("inter_state", "ecommerce", "notified_goods", "other_reg_same_state", "aadhaar_ok") and isinstance(v, bool):
        return {slot: v}, meta
    if slot in ("turnover_current", "turnover_last", "service_income", "b2b_monthly_tax") and isinstance(v, (int, float)):
        # money only if the rule parser heard the same figure (or the same figure in lakh)
        if any(abs(v - n) < 1 or abs(v - n * 100000) < 1 for n in heard_numbers):
            return {slot: float(v)}, meta
        meta["rejected"] = "number_not_heard"
    return {}, meta


EXPLAIN_SYSTEM = """Rephrase the official passage in 2 short sentences for a small shopkeeper, in {lang}.
Keep every number exactly. Do not add facts, advice, promises or outcomes. Do not mention OTPs or passwords."""


def _numbers(s: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?", s.replace(",", "")))


def explain(passage_text: str, lang: str, passages: list[dict]) -> tuple[str, dict]:
    """Plain-language version of an official passage, or the passage itself if the LLM is off or fails the guard."""
    if not enabled():
        return passage_text, {}
    content, meta = _chat(EXPLAIN_SYSTEM.format(lang="Hindi" if lang == "hi" else "simple English"), passage_text, 160)
    if not content:
        return passage_text, meta
    if FORBIDDEN.search(content) or not _numbers(content) <= _numbers(passage_text) | {"1", "2", "3"}:
        meta["rejected"] = "guard"
        return passage_text, meta
    return content, meta
