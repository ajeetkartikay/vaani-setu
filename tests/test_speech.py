"""Speech to text through Sarvam: what is sent, what comes back, and what happens when it fails. No network is used."""
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import main
from app.voice import speech

WAV = ("a.wav", b"RIFF" + b"\0" * 100, "audio/wav")


@pytest.fixture
def sarvam(monkeypatch):
    sent, reply = [], {"status": 200, "json": {"transcript": "Navin Kumar Singh", "language_code": "en-IN"}}

    def answer(request):
        sent.append((dict(request.headers), request.read().decode("utf-8", "replace")))
        return httpx.Response(reply["status"], json=reply["json"])

    client = httpx.Client(transport=httpx.MockTransport(answer))
    monkeypatch.setattr(speech, "_client", lambda: client)
    monkeypatch.setattr(speech, "_used", {"day": "", "n": 0})
    monkeypatch.setattr(speech, "_refused", {"until": 0.0})
    for k in ("SARVAM_API_KEY", "LLM_API_KEY", "LLM_BASE_URL", "SARVAM_STT"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    return sent, reply


def post(kind="name", terms="[]", file=WAV):
    return TestClient(main.app).post("/api/stt", files={"audio": file}, data={"kind": kind, "terms": terms})


def test_a_recording_becomes_words(sarvam):
    sent, _ = sarvam
    r = post("text", json.dumps(["Patna", "Nalanda", 7, "x" * 90]))
    assert r.status_code == 200 and r.json()["transcript"] == "Navin Kumar Singh"
    headers, body = sent[0]
    assert headers["api-subscription-key"] == "test-key"
    assert "saaras:v4" in body and "translit" in body and '["Patna", "Nalanda"]' in body


def test_the_key_never_reaches_the_page(sarvam):
    assert "test-key" not in post().text + TestClient(main.app).get("/api/health").text + TestClient(main.app).post("/api/call/about", json={}).text


@pytest.mark.parametrize("status", [400, 402, 429, 500, 503])
def test_a_failure_is_reported_so_that_the_browser_can_take_over(sarvam, status):
    sarvam[1]["status"] = status
    r = post()
    assert r.status_code >= 500 and "test-key" not in r.text


def test_yes_and_no_are_listened_to_in_hindi_and_names_are_not(sarvam):
    for kind, lang, want in [("yesno", "en", "hi-IN"), ("number", "", "hi-IN"), ("chat", "hi", "hi-IN"), ("chat", "en", "unknown"), ("name", "hi", "unknown")]:
        TestClient(main.app).post("/api/stt", files={"audio": WAV}, data={"kind": kind, "lang": lang})
        assert want in sarvam[0][-1][1], (kind, lang)


def test_an_answer_in_another_script_is_listened_to_again_in_hindi(sarvam):
    sarvam[1]["json"] = {"transcript": "ਸਮਾਂ", "language_code": "pa-IN"}
    post("chat")
    assert len(sarvam[0]) == 2 and "hi-IN" in sarvam[0][1][1]


def test_the_daily_limit_holds(sarvam, monkeypatch):
    monkeypatch.setattr(speech, "DAILY", 2)
    assert [post().status_code < 400 for _ in range(3)] == [True, True, False]


def test_too_long_or_empty_sound_is_refused(sarvam):
    assert post(file=("a.wav", b"", "audio/wav")).status_code >= 400
    assert post(file=("a.wav", b"\0" * (speech.MAX_AUDIO + 1), "audio/wav")).status_code >= 400
    assert not sarvam[0]


def test_one_sarvam_key_is_enough_but_another_company_s_key_is_never_sent(sarvam, monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY")
    monkeypatch.setenv("LLM_API_KEY", "llm-key")
    assert speech.stt_enabled()                          # Sarvam is the language model unless another is set
    for other in ("https://api.example.com/v1", "https://example.com/api.sarvam.ai"):
        monkeypatch.setenv("LLM_BASE_URL", other)
        assert not speech.stt_enabled()
    monkeypatch.setenv("LLM_BASE_URL", "https://api.sarvam.ai/v2")
    assert speech.stt_enabled()
    monkeypatch.setenv("SARVAM_STT", "off")
    assert not speech.stt_enabled() and post().status_code == 503


def test_the_page_is_told_which_ear_to_use(sarvam, monkeypatch):
    ear = lambda: TestClient(main.app).post("/api/call/about", json={}).json().get("ear")
    assert ear() is True
    monkeypatch.delenv("SARVAM_API_KEY")
    assert ear() is False


def test_a_short_refusal_is_tried_once_more(sarvam, monkeypatch):
    monkeypatch.setattr(speech.time, "sleep", lambda s: sarvam[1].update(status=200))
    sarvam[1]["status"] = 429
    assert post().json()["transcript"] == "Navin Kumar Singh" and len(sarvam[0]) == 2


@pytest.mark.parametrize("status,rests", [(401, True), (402, True), (403, True), (429, False), (500, False), (503, False)])
def test_when_the_credit_is_used_up_pages_go_straight_to_the_browser(sarvam, monkeypatch, status, rests):
    sarvam[1]["status"] = status
    monkeypatch.setattr(speech.time, "sleep", lambda s: None)
    assert post().status_code == 502
    asked = len(sarvam[0])
    assert speech.stt_enabled() is not rests
    assert TestClient(main.app).post("/api/call/about", json={}).json()["ear"] is not rests
    if rests:
        assert post().status_code == 503 and len(sarvam[0]) == asked, "Sarvam was asked again although it cannot help"
        monkeypatch.setitem(speech._refused, "until", 1.0)          # ten minutes later, credit may have been added
        assert speech.stt_enabled()
