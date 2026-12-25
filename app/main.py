"""Vaani Setu API. Run: uvicorn app.main:app --reload"""
from __future__ import annotations

import os
import time

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import dialog, llm, pack, retrieval, webapi
from .voice import speech

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = FastAPI(title="Vaani Setu", version="0.1.0")

PER_MINUTE = int(os.environ.get("REQUESTS_PER_MINUTE", "150"))
_seen: dict[str, tuple[int, int]] = {}


@app.middleware("http")
async def not_too_fast(request: Request, call_next):
    """A public page with a paid key behind it: one address may only ask so often."""
    if request.url.path.startswith("/api/") and request.url.path != "/api/health":
        who = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "")).split(",")[0].strip()
        now = int(time.time() // 60)
        minute, n = _seen.get(who, (now, 0))
        n = n + 1 if minute == now else 1
        if len(_seen) > 5000:
            _seen.clear()
        _seen[who] = (now, n)
        if n > PER_MINUTE:
            return JSONResponse({"detail": "too many requests, please wait a minute"}, status_code=429)
    return await call_next(request)


class NewSession(BaseModel):
    lang: str = "hi"


class Turn(BaseModel):
    session: str
    text: str


class TTS(BaseModel):
    text: str
    lang: str = "hi"


CALLS = {"start", "turn", "set_lang", "set_consent", "set_doc", "ask_again", "dossier", "dossier_text", "source", "about"}


@app.post("/api/call/{name}")
def call(name: str, args: dict):
    """The screens use only this. The same functions run inside the browser in the public demo."""
    if name not in CALLS:
        raise HTTPException(404, "unknown call")
    if "sid" in args:
        _get(str(args["sid"]))
    try:
        return getattr(webapi, name)(**args)
    except KeyError:
        raise HTTPException(404, "not found") from None
    except (TypeError, ValueError) as e:
        raise HTTPException(422, "wrong input") from e


@app.get("/api/health")
def health():
    return {"ok": True, "llm": llm.enabled(), "sarvam_stt": speech.stt_available(), "sarvam_tts": speech.tts_enabled(),
            "sources_as_of": retrieval.corpus().get("_as_of")}


@app.post("/api/session")
def session(body: NewSession):
    _, r = dialog.new_session(body.lang)
    return r


def _get(sid: str) -> dialog.Session:
    s = dialog.SESSIONS.get(sid)
    if not s:
        raise HTTPException(404, "session not found")
    return s


@app.post("/api/turn")
def turn(body: Turn):
    _get(body.session)
    if len(body.text) > 1000:
        raise HTTPException(413, "too long")
    return dialog.turn(body.session, body.text)


@app.get("/api/pack/{sid}.md", response_class=PlainTextResponse)
def pack_md(sid: str):
    return pack.to_markdown(pack.build(_get(sid)))


@app.get("/api/pack/{sid}.pdf")
def pack_pdf(sid: str):
    p = pack.build(_get(sid))
    return Response(pack.to_pdf(p), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{p["id"]}.pdf"'})


@app.get("/api/pack/{sid}")
def pack_json(sid: str):
    return pack.build(_get(sid))


@app.get("/api/sources")
def sources():
    return retrieval.corpus()


@app.get("/api/search")
def search(q: str):
    return retrieval.search(q, k=3)


@app.post("/api/stt")
async def stt(audio: UploadFile = File(...), lang: str = Form("hi")):
    if not speech.stt_available():
        raise HTTPException(503, "server speech not configured; the browser microphone is used instead")
    data = await audio.read()
    t0 = time.perf_counter()
    try:
        r = speech.transcribe(data, audio.filename or "a.webm", audio.content_type or "audio/webm", lang)
    except Exception as e:  # noqa: BLE001
        return JSONResponse({"error": str(e)[:200]}, status_code=502)
    r["ms"] = round((time.perf_counter() - t0) * 1000)
    return r


@app.post("/api/tts")
def tts(body: TTS):
    if not speech.tts_enabled():
        return Response(status_code=204)
    try:
        return Response(speech.synthesize(body.text, body.lang), media_type="audio/wav")
    except Exception:  # noqa: BLE001
        return Response(status_code=204)


# last, so that it never hides an API route


class Screens(StaticFiles):
    """Browsers must check for a newer copy each time, so a page and its script always come from the same version."""

    def file_response(self, *args, **kwargs):
        r = super().file_response(*args, **kwargs)
        r.headers["Cache-Control"] = "no-cache"
        return r


app.mount("/", Screens(directory=os.path.join(ROOT, "static"), html=True), name="screens")
